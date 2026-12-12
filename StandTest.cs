using System;
using System.Linq;
using System.Reflection;
using System.Web.Services.Protocols;

// Compile this file together with the locally obtained UmmsNp.cs proxy.
// The proxy is intentionally not committed to this public repository.
internal static class StandTest
{
    private const string LocalEndpoint = "http://127.0.0.1:8099/mock";
    private const int ExpectedOperationCount = 9;

    private static object DefaultValue(Type type)
    {
        if (type.IsByRef)
            type = type.GetElementType();
        if (!type.IsValueType || Nullable.GetUnderlyingType(type) != null)
            return null;
        return Activator.CreateInstance(type);
    }

    private static int Main()
    {
        var client = new Umms.UmmsNpImplService();
        client.Url = LocalEndpoint;
        client.Proxy = null;

        var methods = typeof(Umms.UmmsNpImplService)
            .GetMethods(BindingFlags.Instance | BindingFlags.Public)
            .Where(m => m.GetCustomAttributes(typeof(SoapDocumentMethodAttribute), true).Length > 0)
            .Where(m => !m.Name.EndsWith("Async", StringComparison.Ordinal))
            .OrderBy(m => m.Name)
            .ToArray();

        Console.WriteLine("Endpoint: " + client.Url);
        Console.WriteLine("SOAP operations discovered: " + methods.Length);

        if (methods.Length != ExpectedOperationCount)
        {
            Console.Error.WriteLine("Expected exactly " + ExpectedOperationCount +
                                    " SOAP methods; found " + methods.Length + ".");
            return 2;
        }

        int failed = 0;
        foreach (var method in methods)
        {
            try
            {
                var args = method.GetParameters()
                    .Select(p => DefaultValue(p.ParameterType))
                    .ToArray();
                method.Invoke(client, args);
                Console.WriteLine("OK " + method.Name);
            }
            catch (TargetInvocationException ex)
            {
                failed++;
                Console.Error.WriteLine("FAIL " + method.Name + ": " +
                    (ex.InnerException == null ? ex.Message : ex.InnerException.Message));
            }
            catch (Exception ex)
            {
                failed++;
                Console.Error.WriteLine("FAIL " + method.Name + ": " + ex.Message);
            }
        }

        Console.WriteLine("operations: " + methods.Length + ", failed: " + failed);
        return failed == 0 ? 0 : 1;
    }
}
