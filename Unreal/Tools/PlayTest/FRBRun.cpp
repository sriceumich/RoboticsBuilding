#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerInput.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/HUD.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Components/BoxComponent.h"
#include "InputCoreTypes.h"
#include "NavigationSystem.h"
#include "NavigationPath.h"

namespace {
void press(APlayerController* PC,FKey Key,bool down){
   PRAGMA_DISABLE_DEPRECATION_WARNINGS
   PC->InputKey(FInputKeyParams(Key,down?IE_Pressed:IE_Released,down?1.:0.,false));
   PRAGMA_ENABLE_DEPRECATION_WARNINGS
}
template<class T> T& field(UObject* object,const TCHAR* name){
    FProperty* property=object->GetClass()->FindPropertyByName(name);
    check(property && property->GetSize()==sizeof(T));
    return *property->ContainerPtrToValuePtr<T>(object);
}
static bool verifyRoom(AActor* room,int32 index,int32& checked){
    FArrayProperty* objects=FindFProperty<FArrayProperty>(room->GetClass(),TEXT("Furnishings"));
    FArrayProperty* poses=FindFProperty<FArrayProperty>(room->GetClass(),TEXT("Destinations"));
    FScriptArrayHelper refs(objects,objects->ContainerPtrToValuePtr<void>(room));
    FScriptArrayHelper targets(poses,poses->ContainerPtrToValuePtr<void>(room));
    FObjectPropertyBase* reference=CastFieldChecked<FObjectPropertyBase>(objects->Inner);
    int32 count=field<int32>(room,TEXT("ItemCount"));
    if(index!=field<int32>(room,TEXT("ActiveIndex"))||count<=0||count!=refs.Num()||targets.Num()!=count*field<int32>(room,TEXT("LayoutCount")))return false;
    for(int32 j=0;j<count;j++){
        AActor* piece=Cast<AActor>(reference->GetObjectPropertyValue(refs.GetRawPtr(j)));
        FTransform* desired=reinterpret_cast<FTransform*>(targets.GetRawPtr(index*count+j));
        if(!piece||!piece->GetActorTransform().Equals(*desired,.05))return false;
        const auto* component=Cast<UStaticMeshComponent>(piece->GetRootComponent());
        if(!component||component->Mobility!=EComponentMobility::Movable)return false;
        if(component->IsCollisionEnabled()&&!component->CanEverAffectNavigation())return false;
        checked++;
    }
    return true;
}
// Climb and descend the collaboration stair using the visitor's regular
// walk input. Record the arrival height after braking on each landing.
static bool commons(UWorld* world,APlayerController* pc,APawn* pawn,float dt){
    static int32 phase=0;
    static float timer=0.;
    static FVector top,bottom;
    if(phase==5)return true;
    if(!phase){
        for(TActorIterator<AStaticMeshActor> it(world);it;++it){
            const UStaticMesh* m=it->GetStaticMeshComponent()->GetStaticMesh();
            if(m&&m->GetName()==TEXT("SM_commons_stair")){
                top=it->GetActorLocation()+FVector(-60.,0.,442.);
                bottom=it->GetActorLocation()+FVector(813.687,0.,0.);
                break;
            }
        }
        if(bottom.IsNearlyZero()){
            UE_LOG(LogTemp,Error,TEXT("FRBSTAIR missing assembly"));
            FPlatformMisc::RequestExit(false);
            return false;
        }
        pawn->GetMovementComponent()->StopMovementImmediately();
        pc->SetControlRotation(FRotator(0,180,0));
        pawn->SetActorLocationAndRotation(bottom+FVector(0,0,92),FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
        phase=1;
        timer=0.;
        press(pc,EKeys::W,true);
        return false;
    }
    timer+=dt;
    const bool ascending=phase<3;
    const FVector at=pawn->GetActorLocation();
    const FVector goal=ascending?top:bottom;
    if(timer>7.f||at.Z<bottom.Z+50.||FMath::Abs(at.Y-bottom.Y)>30.){
        UE_LOG(LogTemp,Error,TEXT("FRBSTAIR blocked phase=%d player=%s"),phase,*at.ToString());
        FPlatformMisc::RequestExit(false);
        return false;
    }
    if(phase==1||phase==3){
        if(ascending?at.X<=goal.X+18.:at.X>=goal.X-18.){
            press(pc,EKeys::W,false);
            timer=0.;
            phase++;
        }
        return false;
    }
    if(timer<.6f)return false;
    if(FMath::Abs(at.Z-goal.Z-90.)>3.){
        UE_LOG(LogTemp,Error,TEXT("FRBSTAIR missed landing phase=%d player=%s"),phase,*at.ToString());
        FPlatformMisc::RequestExit(false);
        return false;
    }
    UE_LOG(LogTemp,Display,TEXT("FRBSTAIR %s PASS z=%.2f"),ascending?TEXT("L3"):TEXT("L2"),at.Z);
    timer=0.;
    phase++;
    if(ascending){
        pc->SetControlRotation(FRotator::ZeroRotator);
        press(pc,EKeys::W,true);
    }
    return phase==5;
}

// Test both approaches, collision on the moving panes, clear-path navigation,
// a held key, trapped-pawn protection and manual reversal during travel.
static bool runPanel=false;
static void partition(UWorld* world,APlayerController* pc,APawn* pawn,float dt){
    static AActor* wall=nullptr;
    static int32 phase=0,checks=0;
    static UBoxComponent* obstacle=nullptr;
    static double stopped=0.;
    static float timer=0.;
    static double navWait=0.,low=1.,last=-1.;
    if(!wall){
        for(TActorIterator<AActor> it(world);it;++it)if(it->GetClass()->GetName()==TEXT("BP_FRBPartition_C"))wall=*it;
        if(!wall){UE_LOG(LogTemp,Error,TEXT("FRBGLASS FAIL missing controller"));FPlatformMisc::RequestExit(false);return;}
    }
    const double p=field<double>(wall,TEXT("Progress")),goal=field<double>(wall,TEXT("Goal"));
    const double rate=field<double>(wall,TEXT("TravelRate"));
    const FVector center=wall->GetActorLocation();
    const FVector axis=(field<FVector>(wall,TEXT("EdgeB"))-field<FVector>(wall,TEXT("EdgeA"))).GetSafeNormal2D();
    const FVector normal(-axis.Y,axis.X,0.);
    const FVector player=pawn->GetActorLocation();
    const double side=FVector::DotProduct(player-center,normal);
    auto fail=[&](const TCHAR* reason){
        UE_LOG(LogTemp,Error,TEXT("FRBGLASS FAIL %s phase=%d time=%.3f p=%.5f goal=%.2f side=%.1f player=%s"),
            reason,phase,timer,p,goal,side,*player.ToString());
        FPlatformMisc::RequestExit(false);
    };
    auto move=[&](int step){
        timer=0.;phase=step;navWait=FPlatformTime::Seconds();
        UE_LOG(LogTemp,Display,TEXT("FRBGLASS phase=%d p=%.4f d=%.1f"),phase,p,side);
    };
    auto place=[&](double gap){
        pawn->GetMovementComponent()->StopMovementImmediately();
        pc->SetControlRotation(normal.Rotation());
        pawn->SetActorLocationAndRotation(center+normal*gap+FVector(0,0,2),normal.Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
    };
    auto refs=[&](const TCHAR* name){
        auto* prop=FindFProperty<FArrayProperty>(wall->GetClass(),name);
        return FScriptArrayHelper(prop,prop->ContainerPtrToValuePtr<void>(wall));
    };
    auto panes=refs(TEXT("Panels")),stops=refs(TEXT("Shut")),stacks=refs(TEXT("Stacked"));
    auto* ref=CastFieldChecked<FObjectPropertyBase>(FindFProperty<FArrayProperty>(wall->GetClass(),TEXT("Panels"))->Inner);
    if(panes.Num()!=4||stops.Num()!=4||stacks.Num()!=4){fail(TEXT("Count"));return;}
    FCollisionQueryParams params;
    params.AddIgnoredActor(pawn);
    for(int32 i=0;i<4;i++){
        AActor* pane=Cast<AActor>(ref->GetObjectPropertyValue(panes.GetRawPtr(i)));
        auto* comp=pane?Cast<UStaticMeshComponent>(pane->GetRootComponent()):nullptr;
        const FVector stop=*reinterpret_cast<FVector*>(stops.GetRawPtr(i));
        const FVector stack=*reinterpret_cast<FVector*>(stacks.GetRawPtr(i));
        if(!comp||comp->Mobility!=EComponentMobility::Movable||!comp->IsCollisionEnabled()||!comp->CanEverAffectNavigation()||
           FVector::Dist(pane->GetActorLocation(),FMath::Lerp(stop,stack,p))>.04){fail(TEXT("Track"));return;}
        if(p<.001||p>.999){
            FHitResult hit;
            FVector pos=stop+FVector(0,0,90.);
            bool blocked=world->LineTraceSingleByChannel(hit,pos-normal*35.,pos+normal*35.,ECC_Visibility,params);
            if(p<.001?(!blocked||hit.GetActor()!=pane):blocked){fail(TEXT("Collision"));return;}
        }
        ++checks;
    }
    if(last>=0.&&FMath::Abs(last-p)>rate*dt+.00001){fail(TEXT("Travel rate"));return;}
    last=p;
    auto clear=[&](){
        auto* nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(world);
        FNavLocation a,b;
        const FVector foot=center-FVector(0.,0.,85.);
        if(!nav||!nav->ProjectPointToNavigation(foot-normal*80.,a,FVector(21.,21.,34.))||
           !nav->ProjectPointToNavigation(foot+normal*80.,b,FVector(21.,21.,34.)))return false;
        auto* path=UNavigationSystemV1::FindPathToLocationSynchronously(world,a.Location,b.Location);
        return path&&path->IsValid()&&!path->IsPartial()&&path->GetPathLength()<205.;
    };
    timer+=dt;
    if(timer>14.){fail(TEXT("Timeout"));return;}
    if((phase==3||phase==8)&&timer>1./rate+.6&&UNavigationSystemV1::IsNavigationBeingBuilt(world)){
        if(FPlatformTime::Seconds()-navWait>20.){fail(TEXT("Navigation timeout"));return;}
        FPlatformProcess::Sleep(.005f);timer-=dt;return;
    }
    if(phase>=2&&FMath::Abs(player.Z-center.Z)>15.){fail(TEXT("Floor"));return;}
    if(phase==0){
        press(pc,EKeys::F,true);move(1);
    }else if(phase==1&&timer>.22){
        if(p>.0001||goal>.0001||clear()){fail(TEXT("Outside"));return;}
        press(pc,EKeys::F,false);place(-152.);move(2);
    }else if(phase==2&&timer>.30){
        if(!pc->GetHUD()||!field<FString>(pc->GetHUD(),TEXT("PartitionHint")).Contains(TEXT("Open glass"))){fail(TEXT("HUD"));return;}
        press(pc,EKeys::F,true);move(3);
    }else if(phase==3&&timer>1./rate+.6){
        if(p<.999||!clear()){fail(TEXT("Open route"));return;}
        press(pc,EKeys::F,false);place(0.);move(4);
    }else if(phase==4&&timer>.24){
        press(pc,EKeys::F,true);move(5);
    }else if(phase==5){
        if(timer>.09)press(pc,EKeys::F,false);
        low=FMath::Min(low,p);
        if(timer>2./rate+.3){
            if(p<.999||low>.7||low<.08||FMath::Abs(side)>5.){fail(TEXT("Obstruction"));return;}
            place(-140.);move(6);
        }
    }else if(phase==6&&timer>.2){
        press(pc,EKeys::W,true);move(7);
    }else if(phase==7&&side>96.){
        press(pc,EKeys::W,false);press(pc,EKeys::F,true);move(8);
    }else if(phase==8&&timer>1./rate+.6){
        if(p>.0001||clear()||side<90.){fail(TEXT("Closed route"));return;}
        press(pc,EKeys::F,false);move(9);
    }else if(phase==9&&timer>.2){
        press(pc,EKeys::F,true);move(10);
    }else if(phase==10){
        if(timer>.08)press(pc,EKeys::F,false);
        if(timer>.35/rate){
            if(FMath::Abs(p-.35)>.025){fail(TEXT("Linear travel"));return;}
            press(pc,EKeys::F,true);move(11);
        }
    }else if(phase==11&&timer>.5/rate){
        if(p>.0001||goal>.0001){fail(TEXT("Reverse"));return;}
        press(pc,EKeys::F,false);
        // Put a physics-body test shape in one parking track. Opening
        // must pause until the obstruction clears, then resume unaided.
        auto* fixture=world->SpawnActor<AActor>();
        obstacle=NewObject<UBoxComponent>(fixture);
        fixture->SetRootComponent(obstacle);
        obstacle->SetBoxExtent(FVector(5.,5.,10.));
        obstacle->SetCanEverAffectNavigation(false);
        obstacle->SetCollisionObjectType(ECC_PhysicsBody);
        obstacle->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        obstacle->SetCollisionResponseToAllChannels(ECR_Block);
        obstacle->SetWorldLocation(*reinterpret_cast<FVector*>(stacks.GetRawPtr(0))+FVector(0.,0.,110.));
        obstacle->RegisterComponent();
        move(12);
    }else if(phase==12&&timer>.2){
        press(pc,EKeys::F,true);move(13);
    }else if(phase==13&&timer>1./rate+.4){
        if(p<.04||p>.95||goal<.99){fail(TEXT("Stack obstruction"));return;}
        stopped=p;move(14);
    }else if(phase==14&&timer>.5){
        if(FMath::Abs(p-stopped)>.0001){fail(TEXT("Paused travel"));return;}
        obstacle->GetOwner()->Destroy();move(15);
    }else if(phase==15&&timer>1./rate+.2){
        if(p<.999){fail(TEXT("Resume"));return;}
        UE_LOG(LogTemp,Display,TEXT("FRBGLASS pause=%.4f resumed=1"),stopped);
        UE_LOG(LogTemp,Display,TEXT("FRBGLASS PASS panels=4 samples=%d obstruction=%.4f nav=1 crossed=1 reverse=1"),checks,low);
        FPlatformMisc::RequestExit(false);
    }
}

static bool runDoors=false;
// Verify moving collision, direct navigation across each opening and
// ordinary visitor movement in both directions. Only the long transfers
// between tests use teleportation.
static void testDoors(UWorld* world,APlayerController* pc,APawn* pawn,float dt){
    static TArray<AActor*> pairs;
    static int32 trial=0,phase=0,checkedLeaves=0,steps=0;
    static float timer=0.;
    static double navWait=0., previous=0.;
    static FVector pivots[2];
    if(!pairs.Num()){
        for(TActorIterator<AActor> it(world);it;++it)
            if(it->GetClass()->GetName()==TEXT("BP_FRBDoor_C"))pairs.Add(*it);
        if(!pairs.Num()){
            UE_LOG(LogTemp,Error,TEXT("FRBDOOR FAIL no pairs"));
            FPlatformMisc::RequestExit(false);
            return;
        }
    }
    AActor* controller=pairs[trial/2];
    const FString id=field<FString>(controller,TEXT("DoorID"));
    const double progress=field<double>(controller,TEXT("Progress"));
    const double hold=field<double>(controller,TEXT("HoldTime"));
    const double rate=field<double>(controller,TEXT("TravelRate"));
    const FVector center=controller->GetActorLocation();
    AActor* leaves[]={field<AActor*>(controller,TEXT("LeftLeaf")),field<AActor*>(controller,TEXT("RightLeaf"))};
    const FVector along=(leaves[1]->GetActorLocation()-leaves[0]->GetActorLocation()).GetSafeNormal2D();
    const FVector axis=FVector(-along.Y,along.X,0.)*(trial%2?-1.:1.);
    const FVector player=pawn->GetActorLocation();
    const double distance=FVector::DotProduct(player-center,axis);
    auto fail=[&](const TCHAR* why){
        UE_LOG(LogTemp,Error,TEXT("FRBDOOR FAIL %s id=%s side=%d phase=%d t=%.3f progress=%.4f player=%s d=%.1f"),
            why,*id,trial%2,phase,timer,progress,*player.ToString(),distance);
        FPlatformMisc::RequestExit(false);
    };
    auto relocate=[&](FVector location){
        pawn->GetMovementComponent()->StopMovementImmediately();
        pc->SetControlRotation(axis.Rotation());
        pawn->SetActorLocationAndRotation(location,axis.Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
    };
    auto clearRoute=[&](){
        UNavigationSystemV1* nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(world);
        FNavLocation a,b;
        const FVector foot=center-FVector(0.,0.,85.);
        if(!nav||!nav->ProjectPointToNavigation(foot-axis*65.,a,FVector(23.,23.,34.))||
           !nav->ProjectPointToNavigation(foot+axis*65.,b,FVector(23.,23.,34.)))return false;
        auto* path=UNavigationSystemV1::FindPathToLocationSynchronously(world,a.Location,b.Location);
        return path&&path->IsValid()&&!path->IsPartial()&&path->GetPathLength()<205.;
    };
    auto checkTrace=[&](bool closed){
        FCollisionQueryParams params;
        params.AddIgnoredActor(pawn);
        for(int32 j=0;j<2;j++){
            FVector origin=FMath::Lerp(center,leaves[j]->GetActorLocation()+FVector(0.,0.,90.),.43);
            FHitResult hit;
            bool blocked=world->LineTraceSingleByChannel(hit,origin-axis*45.,origin+axis*45.,ECC_Visibility,params);
            if(closed?(!blocked||hit.GetActor()!=leaves[j]):blocked)return false;
        }
        return true;
    };
    auto advance=[&](int32 p){
        phase=p;
        timer=0.f;
        navWait=FPlatformTime::Seconds();
    };
    if(phase==0){
        relocate(FVector(1382.85,195.,92.));
        for(int32 j=0;j<2;j++)pivots[j]=leaves[j]->GetActorLocation();
        previous=progress;
        steps=0;
        advance(1);
        return;
    }
    timer+=dt;
    if(FMath::Abs(previous-progress)>dt*rate+.001||progress<0.||progress>1.){fail(TEXT("Discontinuous motion"));return;}
    previous=progress;
    for(int32 j=0;j<2;j++){
        double start=field<double>(controller,j?TEXT("RightYaw"):TEXT("LeftYaw"));
        double turn=field<double>(controller,j?TEXT("RightTurn"):TEXT("LeftTurn"));
        double yaw=start+turn*progress*progress*(3.-2.*progress);
        auto* component=Cast<UStaticMeshComponent>(leaves[j]->GetRootComponent());
        if(!component||!component->CanEverAffectNavigation()||!component->IsCollisionEnabled()||
           component->Mobility!=EComponentMobility::Movable||
           FVector::Dist(pivots[j],leaves[j]->GetActorLocation())>.05||
           FMath::Abs(FRotator::NormalizeAxis(leaves[j]->GetActorRotation().Yaw-yaw))>.01){
            UE_LOG(LogTemp,Error,TEXT("FRBDOOR pivot %.2f rotation %.3f target %.3f mobility %d collision %d nav %d amount %.5f"),FVector::Dist(pivots[j],leaves[j]->GetActorLocation()),leaves[j]->GetActorRotation().Yaw,yaw,component?int32(component->Mobility):-1,component?component->IsCollisionEnabled():-1,component?component->CanEverAffectNavigation():-1,field<double>(controller,TEXT("Amount")));
            fail(TEXT("Hinge"));return;
        }
        checkedLeaves++;
    }
    if(timer>12.){fail(TEXT("Timeout"));return;}
    if(phase==6){
        // At the atrium, approach continuously from beyond the trigger
        // radius and keep walking while the two leaves are moving.
        if(distance< -230. && progress>.001){fail(TEXT("Early opening"));return;}
        if(distance> -195. && progress<.01){fail(TEXT("Late opening"));return;}
        if(progress>.001&&progress<.999)steps++;
        if(timer>2.2||FMath::Abs(player.Z-center.Z)>15.){fail(TEXT("Continuous crossing"));return;}
        if(distance>43.){
            press(pc,EKeys::W,false);
            UE_LOG(LogTemp,Display,TEXT("FRBDOOR continuous side=%d seconds=%.3f"),trial%2,timer);
            advance(2);
        }
        return;
    }
    if(phase==1||phase==2||phase==5){
        const bool opening=phase==2;
        const double delay=opening?0.:hold;
        if(opening&&progress>.001&&progress<.999)steps++;
        if(phase==5&&timer<hold-.06&&progress<.999){fail(TEXT("Hold delay"));return;}
        if(timer<delay+1./rate+.65)return;
        if(opening?(progress<.999||steps<20):progress>.001){fail(TEXT("Travel"));return;}
        if(UNavigationSystemV1::IsNavigationBeingBuilt(world)){
            if(FPlatformTime::Seconds()-navWait>20.){fail(TEXT("Nav timeout"));return;}
            timer-=dt;
            FPlatformProcess::Sleep(.005f);
            return;
        }
        if(!checkTrace(!opening)){fail(TEXT("Collision"));return;}
        if(clearRoute()!=opening){fail(TEXT("Nav route"));return;}
        if(phase==1){
            if(id==TEXT("walk_atrium")){
                relocate(center-axis*275.+FVector(0.,0.,2.));
                press(pc,EKeys::W,true);
                advance(6);
            }else{
                relocate(center-axis*122.+FVector(0.,0.,2.));
                advance(2);
            }
        }else if(phase==2){
            if(id==TEXT("walk_atrium"))advance(4);
            else{
                press(pc,EKeys::W,true);
                advance(3);
            }
        }else{
            UE_LOG(LogTemp,Display,TEXT("FRBDOOR id=%s side=%d steps=%d nav=1 collision=1 crossed=1 closed=1"),*id,trial%2,steps);
            trial++;
            if(trial==2*pairs.Num()){
                UE_LOG(LogTemp,Display,TEXT("FRBDOOR PASS pairs=%d crossings=%d samples=%d"),pairs.Num(),trial,checkedLeaves);
                runPanel=true;
            }else advance(0);
        }
    }else if(phase==3){
        if(progress<.999||FMath::Abs(player.Z-center.Z)>15.){fail(TEXT("Blocked crossing"));return;}
        if(distance>43.){
            press(pc,EKeys::W,false);
            advance(4);
        }
    }else if(phase==4){
        if(progress<.999||distance<30.){fail(TEXT("Occupied threshold"));return;}
        if(timer>hold+.3){
            relocate(FVector(1382.85,195.,92.));
            advance(5);
        }
    }
}

// Exercise room switching with actual key events, including a held key and
// an outside press. Verify all rooms remain independent and reset to preset 0.
static void rooms(UWorld* world,APlayerController* pc,APawn* pawn){
    static TArray<AActor*> all;
    static int32 room=-1, selected=0, step=0, passes=0, poses=0;
    auto fail=[&](const TCHAR* test){
        UE_LOG(LogTemp,Error,TEXT("FRBROOM FAIL %s room=%d preset=%d"),test,room,selected);
        FPlatformMisc::RequestExit(false);
    };
    if(!all.Num()){
        for(TActorIterator<AActor> it(world);it;++it)if(it->GetClass()->GetName()==TEXT("BP_FRBRoom_C"))all.Add(*it);
        if(!all.Num()){fail(TEXT("No controllers"));return;}
    }
    AActor* current=room<0?nullptr:all[room];
    step++;
    if(step==1&&current){
        FVector at=field<FVector>(current,TEXT("StandPoint"));
        // Begin slightly off the clear spot so we check the controller
        // actually relocates us before the furniture changes.
        pawn->SetActorLocation(at+FVector(8.,0.,.5),false,nullptr,ETeleportType::TeleportPhysics);
    }
    if(step==5)press(pc,EKeys::L,true);
    if(step==14)press(pc,EKeys::L,false);
    if(step<20)return;
    // Recast only needs to update changed areas. Wait for those jobs, then
    // project the shared visitor point onto traversable floor in this preset.
    static double started=0.;
    if(step==20)started=FPlatformTime::Seconds();
    if(current&&UNavigationSystemV1::IsNavigationBeingBuilt(world)){
        if(FPlatformTime::Seconds()-started>20.){fail(TEXT("Nav update timeout"));return;}
        FPlatformProcess::Sleep(.005f);
        return;
    }
    if(current){
        int32 count=field<int32>(current,TEXT("LayoutCount"));
        selected=(selected+1)%count;
        const FString id=field<FString>(current,TEXT("RoomNumber"));
        const FString caption=field<FString>(pc->GetHUD(),TEXT("LayoutHint"));
        auto labels=field<TArray<FString>>(current,TEXT("Labels"));
        const FVector at=field<FVector>(current,TEXT("StandPoint"));
        if(!caption.StartsWith(id)||caption!=labels[selected]){fail(TEXT("Caption"));return;}
        if(FVector::Dist2D(pawn->GetActorLocation(),at)>4.||FMath::Abs(pawn->GetActorLocation().Z-at.Z)>6.){fail(TEXT("Clear point"));return;}
        UNavigationSystemV1* nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(world);
        FNavLocation projected;
        if(!nav||!nav->ProjectPointToNavigation(at-FVector(0.,0.,87.),projected,FVector(45,45,45))){
            UE_LOG(LogTemp,Error,TEXT("FRBROOM no floor at %s: %s"),*id,*at.ToString());
            fail(TEXT("Nav floor"));return;
        }
        if(!verifyRoom(current,selected,poses)){fail(TEXT("Placement"));return;}
        UE_LOG(LogTemp,Display,TEXT("FRBROOM id=%s preset=%d transforms=%d nav=1 hint=%s"),*id,selected,field<int32>(current,TEXT("ItemCount")),*caption);
        passes++;
    }
    for(AActor* other:all)if(other!=current && field<int32>(other,TEXT("ActiveIndex"))!=0){fail(TEXT("Isolation"));return;}
    step=0;
    if(!selected)room++;
    if(room==all.Num()){
       UE_LOG(LogTemp,Display,TEXT("FRBROOM PASS rooms=%d cycles=%d transforms=%d"),all.Num(),passes,poses);
       runDoors=true;
    }
}

// Exercise real player input. Move the pawn directly between test areas
// to isolate both elevator routes and individual room configurations.
void tick(UWorld* W,ELevelTick Tick,float dt) {
 if(!W||!W->IsGameWorld())return;
 auto* PC=W->GetFirstPlayerController();
 APawn* Pawn=PC?PC->GetPawn():nullptr;
 if(!Pawn)return;
 static float elapsed=0;
 static int state=0;
 static AStaticMeshActor* cars[2]={nullptr,nullptr};
 static double maxDrift=0;
 static bool down=false;
 static TArray<AStaticMeshActor*> doors;
 static int doorSamples=0;
 static bool checked=false;
 if(runPanel){partition(W,PC,Pawn,dt);return;}
 if(runDoors){testDoors(W,PC,Pawn,dt);return;}
 if(state==20){if(commons(W,PC,Pawn,dt))rooms(W,PC,Pawn);return;}
 const int i=state<10?0:1, n=state%10;
 const double dest=down?518.:(i?960.:1402.);
 FVector p=Pawn->GetActorLocation();
 if(!cars[0]){
    for(TActorIterator<AStaticMeshActor> It(W); It; ++It){
        UStaticMesh* M=It->GetStaticMeshComponent()->GetStaticMesh();
        if(M && (M->GetName().StartsWith(TEXT("SM_lift_door_"))||M->GetName().StartsWith(TEXT("SM_lift_cab_door_"))))doors.Add(*It);
        if(M && M->GetName()==TEXT("SM_lift_south_car"))cars[0]=*It;
        if(M && M->GetName()==TEXT("SM_lift_north_car"))cars[1]=*It;
    }
    UE_LOG(LogTemp,Display,TEXT("FRBTEST spawn %s %s HUD %s"),*Pawn->GetName(),*p.ToString(),*GetNameSafe(PC->GetHUD()));
 }
 if(!cars[i]) {UE_LOG(LogTemp,Error,TEXT("FRBTEST missing car"));FPlatformMisc::RequestExit(false);return;}
 FVector c=cars[i]->GetActorLocation();
 double y=p.Y-c.Y;
 elapsed+=dt;
 auto go=[&](int step){
    UE_LOG(LogTemp,Display,TEXT("FRBTEST phase=%d sec=%.2f pawn=(%.2f %.2f %.2f) car=%.2f"),state,elapsed,p.X,p.Y,p.Z,c.Z);
    elapsed=0;state=step;
 };
 if(elapsed>14 || p.Z < -100.){
    go(100);
    UE_LOG(LogTemp,Error,TEXT("FRBTEST FAIL at %s yaw=%f"),*p.ToString(),Pawn->GetActorRotation().Yaw);
    FPlatformMisc::RequestExit(false);return;
 }
 if(doors.Num()!=20){UE_LOG(LogTemp,Error,TEXT("FRBTEST door count %d"),doors.Num());FPlatformMisc::RequestExit(false);return;}
 double open=0.;
 for(AStaticMeshActor* door:doors){
    auto pt=door->GetActorLocation();
    if(FMath::Abs(pt.Y-c.Y)>1.)continue;
    const auto mesh=door->GetStaticMeshComponent()->GetStaticMesh()->GetName();
    const bool cab=mesh.Contains(TEXT("cab_door"));
    const double slide=(pt.X-c.X) * (mesh.EndsWith(TEXT("left"))?-1.:1.);
    const bool landing=FMath::Abs(pt.Z-c.Z)<.01;
    const bool onLevel=FMath::Abs(c.Z)<.01||FMath::Abs(c.Z-518.)<.01||FMath::Abs(c.Z-960.)<.01||FMath::Abs(c.Z-1402.)<.01;
    if(slide<-.01||slide>62.01||(cab&&!landing)||((!landing||!onLevel)&&slide>.01)){
        UE_LOG(LogTemp,Error,TEXT("FRBTEST door mismatch %s z %.3f car %.3f offset %.3f"),*mesh,pt.Z,c.Z,slide);
        FPlatformMisc::RequestExit(false);return;
    }
    if(landing)open+=slide;
    ++doorSamples;
 }
 if((n==3||n==8||n==9)&&FMath::Abs(open-248.)>.05){UE_LOG(LogTemp,Error,TEXT("FRBTEST door opening %f"),open);FPlatformMisc::RequestExit(false);return;}
 auto navcheck=[&](int bank,double z){
    UNavigationSystemV1* NS=FNavigationSystem::GetCurrent<UNavigationSystemV1>(W);
    const FVector pos=cars[bank]->GetActorLocation();
    FVector a(pos.X,pos.Y+135,z+5), b(pos.X,pos.Y-115,z+5);
    FNavLocation A,B;
    bool lobby = NS && NS->ProjectPointToNavigation(a,A,FVector(30,30,60));
    bool cabin = NS && NS->ProjectPointToNavigation(b,B,FVector(30,30,60));
    UNavigationPath* path = (lobby&&cabin)?UNavigationSystemV1::FindPathToLocationSynchronously(W,A.Location,B.Location):nullptr;
    bool route = path && path->IsValid()&&!path->IsPartial();
    UE_LOG(LogTemp,Display,TEXT("FRBNAV phase=%d bank=%d z=%.1f car=%.1f lobby=%d cabin=%d route=%d"),state,bank,z,pos.Z,lobby,cabin,route);
    return lobby && !cabin && !route;
 };
 // Wait for the empty swing doors to settle and for Recast to finish
 // each queued tile update before testing all eight landing surfaces.
 if(!checked&&elapsed>3.){
    static double started=FPlatformTime::Seconds(),idleSince=started;
    const double now=FPlatformTime::Seconds();
    if(UNavigationSystemV1::IsNavigationBeingBuilt(W))idleSince=now;
    if(now-started>30.){
        UE_LOG(LogTemp,Error,TEXT("FRBNAV startup timed out"));
        FPlatformMisc::RequestExit(false);return;
    }
    if(now-idleSince<.20){
        FPlatformProcess::Sleep(.005f);
        elapsed=3.f;
        return;
    }
    checked=true;
    bool clear=true;
    for(int bank=0;bank<2;bank++){
        for(double z:{0.,518.,960.,1402.}){
            clear=navcheck(bank,z)&&clear;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("FRBNAV initial %s"),clear?TEXT("PASS"):TEXT("FAIL"));
 }
 switch(n){
 case 0: if(elapsed>3.2){navcheck(i,0.);navcheck(i,518.);press(PC,EKeys::E,true);go(state+1);}break;
 case 1: if(elapsed>.1){press(PC,EKeys::E,false);go(state+1);}break;
 case 2: if(elapsed>(i?7.f:.5f)&& FMath::Abs(c.Z)<.1){navcheck(i,0.);press(PC,EKeys::W,true);go(state+1);}break;
 case 3: if(y<-68.){press(PC,EKeys::W,false);go(state+1);}break;
 case 4: if(elapsed>.55){
    if(y< -50 && y> -300){press(PC,i?EKeys::Three:EKeys::Four,true);go(state+1);}
 }break;
 case 5: if(elapsed>.13){press(PC,down?EKeys::Two:(i?EKeys::Three:EKeys::Four),false);go(state+1);}break;
 case 6: {
    const double drift=FMath::Abs((p.Z-c.Z)-90.);
    maxDrift=FMath::Max(maxDrift,drift);
    if(FMath::Abs(c.Z-dest)<.1&&drift<3.)go(state+1);
    break;
 }
 case 7: if(elapsed>2.){navcheck(i,dest);navcheck(i,0.);
    if(!down){down=true;press(PC,EKeys::Two,true);go(state-2);}
    else {press(PC,EKeys::S,true);go(state+1);}
 }break;
 case 8: if(y>110){press(PC,EKeys::S,false);go(state+1);}break;
 case 9: if(elapsed>.65&&FMath::Abs(p.Z-dest-90.)<3.){
    navcheck(i,518.);if(!i){
        FVector next=cars[1]->GetActorLocation();
        Pawn->SetActorLocation(FVector(next.X,next.Y+188.,91.),false,nullptr,ETeleportType::TeleportPhysics);
        down=false;go(10);
    } else {
        go(20);
        UE_LOG(LogTemp,Display,TEXT("FRBTEST %s maxDriftCm=%.4f leafChecks=%d"),maxDrift<5.?TEXT("PASS"):TEXT("FAIL"),maxDrift,doorSamples);
    }
 }break;
 }
}
}
class FRuntimeCheck:public IModuleInterface {
 public:
 virtual void StartupModule() override {
   UE_LOG(LogTemp,Display,TEXT("FRBTEST ready"));
   FWorldDelegates::OnWorldPostActorTick.AddStatic(&tick);
 }
};
IMPLEMENT_MODULE(FRuntimeCheck,FRBRun)
