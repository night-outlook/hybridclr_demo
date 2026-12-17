using System;
using System.IO;
using System.Reflection;
using HybridCLR.Editor.AssemblyShadow;
using UnityEditor;
using UnityEngine;

// Place in the isolated probe project's Assets/Editor. Only byte-array copies are modified.
public static class NativeTableProbe
{
    public static void Run()
    {
        string root = AssemblyShadowBuildCommands.Argument("-binding", "");
        var assembly = typeof(ShadowWorkflow).Assembly;
        var generation = assembly.GetType("HybridCLR.Editor.AssemblyShadow.ShadowWorkflowGeneration", true);
        var flags = BindingFlags.Static | BindingFlags.NonPublic;
        var output = generation.GetMethod("Read", flags).Invoke(null, new object[] {
            Path.Combine(root, "Inventory"), BuildTarget.StandaloneOSX, "arm64" });
        var verify = assembly.GetType("HybridCLR.Editor.AssemblyShadow.ShadowLinkedBridge", true).GetMethod("Verify", flags);
        var original = File.ReadAllBytes(Path.Combine(root, "Native/GameAssembly.dylib"));
        verify.Invoke(null, new object[] { original, output });
        foreach (var name in new[] { "managed2nativeStub", "native2managedStub", "adjustThunkStub", "fullName2SignatureStub" })
        {
            int table = Convert.ToInt32(AssemblyShadowBuildCommands.Argument("-" + name, ""), 16);
            byte[] bytes = (byte[])original.Clone();
            int other = table + 24;
            while (BitConverter.ToUInt64(bytes, other) == BitConverter.ToUInt64(bytes, table + 8)) other += 16;
            if (BitConverter.ToUInt64(bytes, other) == 0) throw new Exception("No distinct target");
            Buffer.BlockCopy(original, other, bytes, table + 8, 8);
            try { verify.Invoke(null, new object[] { bytes, output }); }
            catch (TargetInvocationException e) when (e.InnerException.Message.Contains("WorkflowNativeTable"))
            {
                Debug.Log("Rejected substituted target " + name + " " + e.InnerException.Message);
                continue;
            }
            throw new Exception("Accepted target substitution " + name);
        }
        Debug.Log("NativeTableProbe PASS");
    }
}
