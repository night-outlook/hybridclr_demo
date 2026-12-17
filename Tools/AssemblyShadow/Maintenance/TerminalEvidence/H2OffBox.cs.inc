        private static object[] h2Boxes;
        private static void CheckOffBoxing(string nonce)
        {
            var plain = new global::R03.Payload { number = 41 };
            global::R03.Payload? present = new global::R03.Payload { number = 42 };
            global::R03.Payload? empty = null;
            var closed = new global::R03.Cell<int> { number = 43 };
            h2Boxes = new object[] { plain, present, empty, closed, 44 };
            if (h2Boxes[0].GetType() != typeof(global::R03.Payload) ||
                h2Boxes[1].GetType() != typeof(global::R03.Payload) ||
                h2Boxes[2] != null || h2Boxes[3].GetType() != typeof(global::R03.Cell<int>) ||
                ((global::R03.Payload)h2Boxes[0]).number != 41 ||
                ((global::R03.Payload)h2Boxes[1]).number != 42 ||
                ((global::R03.Cell<int>)h2Boxes[3]).number != 43 || (int)h2Boxes[4] != 44)
                throw new InvalidOperationException("OFF physical box result");
            UnityEngine.Debug.Log("[H2OffBox] " + nonce + " Payload=41 Nullable=42 Empty=null Cell=43 Int32=44");
        }
