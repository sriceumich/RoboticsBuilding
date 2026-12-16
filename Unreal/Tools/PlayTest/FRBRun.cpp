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
       FPlatformMisc::RequestExit(false);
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
 if(state==20){rooms(W,PC,Pawn);return;}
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
 if(!checked&&elapsed>1.){
    static double started=FPlatformTime::Seconds();
    if(UNavigationSystemV1::IsNavigationBeingBuilt(W)&&FPlatformTime::Seconds()-started<20.){
        FPlatformProcess::Sleep(.005f);
        elapsed=1.f;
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
