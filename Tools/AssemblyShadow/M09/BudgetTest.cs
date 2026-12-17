using System;
using System.IO;
using System.Reflection;

class BudgetTest
{
    static int Main(string[] args)
    {
        var method = typeof(AssemblyShadow.Startup.FixedStartup).Assembly
            .GetType("AssemblyShadow.Startup.Native", true)
            .GetMethod("Fits", BindingFlags.NonPublic | BindingFlags.Static);
        int checks = 0;
        foreach (string line in File.ReadLines(args[0]))
        {
            string result;
            try
            {
                bool fits = (bool)method.Invoke(null, new object[] { line.Substring(2), new long[] { 101, 202 }, 303L });
                result = fits ? "Y" : "N";
            }
            catch (TargetInvocationException e) when (e.InnerException is FormatException) { result = "E"; }
            if (result != line.Substring(0, 1)) throw new Exception("Case " + checks + " observed " + result);
            Console.WriteLine("case " + (++checks) + " " + result);
        }
        return checks == 7 ? 0 : 1;
    }
}
