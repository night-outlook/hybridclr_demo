using UnityEngine;

namespace Harbor.Bootstrap
{
    // This scene marker never touches either candidate, resources, or activation APIs.
    public sealed class HarborStart : MonoBehaviour
    {
        private void Awake() => Debug.Log("[HarborFixture] bootstrap scene loaded");
    }
}
