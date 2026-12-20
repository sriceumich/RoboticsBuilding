using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace FordRobotics
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class FordWalk : MonoBehaviour
    {
        public FordLiftSystem lifts;
        public Transform entrance;
        public FordRoomLayouts layouts;
        public FordSlidingPartition partition;
        float blockedUntil;
        public CharacterController Body { get; private set; }
        Camera eye;
        float pitch, fall;
        bool showHelp = true;
        GUIStyle header, note, key;
        static readonly Color Navy = new(.012f, .092f, .18f, .96f);
        static readonly Color Maize = new(1, .80f, .075f);

        void Start()
        {
            Body = GetComponent<CharacterController>();
            foreach (var existing in Camera.allCameras)
            {
                if (existing.gameObject.scene != gameObject.scene) continue;
                existing.enabled = false;
                if (existing.CompareTag("MainCamera")) existing.tag = "Untagged";
            }
            eye = new GameObject("Walk Camera").AddComponent<Camera>();
            eye.transform.SetParent(transform, false);
            eye.transform.localPosition = Vector3.up * 1.58f;
            eye.nearClipPlane = .035f;
            eye.farClipPlane = 650;
            eye.fieldOfView = 70;
            eye.tag = "MainCamera";
            GoToLobby(0, 1);
        }

        void Spawn(Vector3 at, Vector3 look)
        {
            Body.enabled = false;
            transform.SetPositionAndRotation(at, Quaternion.LookRotation(look));
            eye.transform.localRotation = Quaternion.identity;
            pitch = fall = 0;
            Body.enabled = true;
        }

        public void GoToLobby(int bank, int floor)
        {
            var b = lifts.banks[bank];
            Spawn(b.Lobby(floor), -b.landings[floor-1].forward);
        }

        public void Walk(Vector2 direction, float dt)
        {
            var travel = Vector2.ClampMagnitude(direction, 1);
            Vector3 velocity = transform.TransformDirection(travel.x, 0, travel.y) * 2.5f;
            fall = Body.isGrounded ? -1.5f : Mathf.Max(-12, fall - 18 * dt);
            Body.Move((velocity + Vector3.up * fall) * dt);
        }

        void Update()
        {
            Vector2 motion = Vector2.zero, look = Vector2.zero;
            int stop = 0;
            bool call = false, change = false, slide = false;
#if ENABLE_INPUT_SYSTEM
            var keyboard = Keyboard.current;
            if (keyboard != null)
            {
                int Axis(Key positive, Key negative) =>
                    (keyboard[positive].isPressed ? 1 : 0) - (keyboard[negative].isPressed ? 1 : 0);
                bool Tap(Key keyCode) => keyboard[keyCode].wasPressedThisFrame;
                motion = new Vector2(Axis(Key.D, Key.A), Axis(Key.W, Key.S));
                look = new Vector2(Axis(Key.RightArrow, Key.LeftArrow), Axis(Key.UpArrow, Key.DownArrow)) * (93 * Time.deltaTime);
                if (Tap(Key.F1)) GoToLobby(0, 1);
                if (Tap(Key.F2)) GoToLobby(1, 1);
                if (Tap(Key.Home)) Spawn(entrance.position + Vector3.up * .035f, -entrance.forward);
                if (Tap(Key.Tab)) showHelp = !showHelp;
                call = Tap(Key.E);
                change = Tap(Key.L);
                slide = Tap(Key.F);
                for (int i = 0; i < 4; ++i)
                    if (Tap(Key.Digit1+i) || Tap(Key.Numpad1+i)) stop = i+1;
            }
            if (Mouse.current != null && Mouse.current.rightButton.isPressed)
                look += Mouse.current.delta.ReadValue() * .16f;
#elif ENABLE_LEGACY_INPUT_MANAGER
            int Axis(KeyCode positive, KeyCode negative) =>
                (Input.GetKey(positive) ? 1 : 0) - (Input.GetKey(negative) ? 1 : 0);
            motion = new Vector2(Axis(KeyCode.D, KeyCode.A), Axis(KeyCode.W, KeyCode.S));
            look = new Vector2(Axis(KeyCode.RightArrow, KeyCode.LeftArrow), Axis(KeyCode.UpArrow, KeyCode.DownArrow)) * (93 * Time.deltaTime);
            if (Input.GetMouseButton(1)) look += new Vector2(Input.GetAxis("Mouse X"), Input.GetAxis("Mouse Y")) * 2;
            if (Input.GetKeyDown(KeyCode.F1)) GoToLobby(0, 1);
            if (Input.GetKeyDown(KeyCode.F2)) GoToLobby(1, 1);
            if (Input.GetKeyDown(KeyCode.Home)) Spawn(entrance.position + Vector3.up * .035f, -entrance.forward);
            if (Input.GetKeyDown(KeyCode.Tab)) showHelp = !showHelp;
            call = Input.GetKeyDown(KeyCode.E);
            change = Input.GetKeyDown(KeyCode.L);
            slide = Input.GetKeyDown(KeyCode.F);
            for (int i = 0; i < 4; ++i)
                if (Input.GetKeyDown(KeyCode.Alpha1+i) || Input.GetKeyDown(KeyCode.Keypad1+i)) stop = i+1;
#endif
            transform.Rotate(0, look.x, 0);
            pitch = Mathf.Clamp(pitch - look.y, -78, 78);
            eye.transform.localRotation = Quaternion.Euler(pitch, 0, 0);
            Walk(motion, Mathf.Min(Time.deltaTime, .08f));
            if (change) NextLayout();
            if (slide) TogglePartition();
            if (call || stop != 0) Operate(call ? 0 : stop);
        }

        public bool TogglePartition() => partition && partition.Toggle(transform.position);

        public bool NextLayout()
        {
            if (!layouts || layouts.At(transform.position) == null) return false;
            bool changed = layouts.Cycle(Body);
            blockedUntil = changed ? 0 : Time.unscaledTime + 2.5f;
            return changed;
        }

        public bool Operate(int stop)
        {
            foreach (var bank in lifts.banks)
            {
                if (stop > 0 && bank.Inside(transform.position)) return bank.Request(stop);
                int landing = bank.AtLanding(transform.position);
                if (stop == 0 && landing != 0) return bank.Request(landing);
            }
            return false;
        }

        static void RectFill(Rect rect, Color shade)
        {
            var previous = GUI.color;
            GUI.color = shade;
            GUI.DrawTexture(rect, Texture2D.whiteTexture);
            GUI.color = previous;
        }

        bool Button(Rect rect, string label, bool active = false)
        {
            RectFill(rect, active ? Maize : rect.Contains(Event.current.mousePosition)
                ? new Color(.22f,.39f,.59f) : new Color(.11f,.23f,.37f));
            key.normal.textColor = active ? Navy : Color.white;
            GUI.Label(rect, label, key);
            return GUI.Button(rect, GUIContent.none, GUIStyle.none);
        }

        void OnGUI()
        {
            if (!eye) return;
            if (header == null)
            {
                header = new GUIStyle(GUI.skin.label) { fontSize = 17, fontStyle = FontStyle.Bold, normal = { textColor = Maize } };
                note = new GUIStyle(GUI.skin.label) { fontSize = 14, normal = { textColor = Color.white } };
                key = new GUIStyle(header) { fontSize = 15, alignment = TextAnchor.MiddleCenter };
            }
            var previous = GUI.matrix;
            float scale = Mathf.Clamp(Screen.width / 1320f, .77f, 1.65f);
            GUI.matrix = Matrix4x4.Scale(Vector3.one * scale);
            if (showHelp)
            {
                float y = Screen.height / scale - 93;
                RectFill(new Rect(16,y,358,77),Navy);
                GUI.Label(new Rect(29,y+7,343,22),"WASD   Walk     Right-drag or arrows   Look",note);
                if (Button(new Rect(29,y+36,94,30),"F1   South")) GoToLobby(0, 1);
                if (Button(new Rect(130,y+36,94,30),"F2   North")) GoToLobby(1, 1);
                if (Button(new Rect(231,y+36,130,30),"Home   Entrance")) Spawn(entrance.position + Vector3.up * .035f, -entrance.forward);
            }
            foreach (var bank in lifts.banks)
            {
                bool aboard = bank.Inside(transform.position);
                int floor = bank.AtLanding(transform.position);
                if (!aboard && floor == 0) continue;
                RectFill(new Rect(16,16,318,132), Navy);
                string title = bank.label + " elevator     /     " + (aboard ? "Cabin" : "Level " + floor);
                GUI.Label(new Rect(29,24,292,28),title,header);
                string status = bank.State + "   ·   Level " + bank.Destination;
                if (bank.Ready)
                    status = aboard ? "Choose a level. Back out with S." :
                             floor == bank.Floor ? "Doors open. Walk into the cabin." : "Car on level " + bank.Floor;
                GUI.Label(new Rect(29,55,300,29),status,note);
                if (!bank.Ready)
                {
                    RectFill(new Rect(30,102,288,5),new Color(.18f,.32f,.52f));
                    float p = bank.State == FordLiftSystem.Phase.Moving ? bank.Progress : bank.Opening;
                    RectFill(new Rect(30,102,288 * p,5), Maize);
                }
                else if (aboard)
                {
                    for (int i=1;i<=4;i++)
                        if (Button(new Rect(29+(i-1)*74,89,68,42),i.ToString(),bank.Floor==i)) Operate(i);
                }
                else if (bank.Floor != floor)
                {
                    if (Button(new Rect(29,89,290,42),"E   Call elevator",true)) Operate(0);
                }
                else GUI.Label(new Rect(29,90,290,40),"Inside, press 1–4 to ride.",note);
                break;
            }
            var room = layouts ? layouts.At(transform.position) : null;
            if (room != null)
            {
                RectFill(new Rect(16,16,330,124), Navy);
                GUI.Label(new Rect(29,23,307,25), room.number + "   " + room.title, header);
                GUI.Label(new Rect(29,51,307,24), Time.unscaledTime < blockedUntil
                    ? "Layout unavailable. Check the aisle." : room.Current + "    " +
                        (room.selected+1) + " / " + room.layouts.Length, note);
                if (Button(new Rect(29,83,304,41),"L    Next layout",true)) NextLayout();
            }
            if (partition && partition.InRange(transform.position))
            {
                float y = room == null ? 16 : 150;
                RectFill(new Rect(16,y,330,116),Navy);
                GUI.Label(new Rect(29,y+8,307,24),"Glass wall     /     1020 and 1010",header);
                string state = partition.Blocked ? "Please clear the track" :
                    partition.IsOpen ? "Open" : partition.IsClosed ? "Closed" :
                    partition.TargetOpen ? "Opening" : "Closing";
                GUI.Label(new Rect(29,y+35,307,22),state,note);
                if (Button(new Rect(29,y+65,304,38),partition.TargetOpen ?
                    "F    Close glass wall" : "F    Open glass wall",true)) TogglePartition();
            }
            GUI.matrix = previous;
        }
    }
}
