using System.Net.Http.Headers;
using System.Security.Cryptography;
using System.Text;
using System.Xml.Linq;

namespace Umms.ModernClient;

public sealed class UmmsSoapClient(HttpClient httpClient)
{
    private static readonly XNamespace SoapEnv = "http://schemas." + "xmlsoap.org/soap/envelope/";
    private static readonly XNamespace Np = "http://fms.gov.ru";

    public async Task<string> SendAsync(string opName, XElement? arg0, CancellationToken ct = default)
    {
        var op = new XElement(Np + opName);
        if (arg0 is not null) op.Add(new XElement("arg0", arg0));
        var env = new XDocument(new XElement(SoapEnv + "Envelope",
            new XAttribute(XNamespace.Xmlns + "soapenv", SoapEnv),
            new XAttribute(XNamespace.Xmlns + "np", Np), new XElement(SoapEnv + "Body", op)));
        using var content = new StringContent(env.ToString(), Encoding.UTF8, "text/xml");
        content.Headers.ContentType = new MediaTypeHeaderValue("text/xml") { CharSet = "utf-8" };
        using var resp = await httpClient.PostAsync("/mock", content, ct);
        var xml = await resp.Content.ReadAsStringAsync(ct);
        var fault = XDocument.Parse(xml).Descendants(SoapEnv + "Fault").FirstOrDefault();
        if (fault is not null) throw new InvalidOperationException(fault.Element("faultstring")?.Value ?? "SOAP Fault");
        return xml;
    }

    public static byte[] EncryptAes256(string xml, string pass)
    {
        using var aes = Aes.Create();
        aes.Key = SHA256.HashData(Encoding.UTF8.GetBytes(pass));
        aes.GenerateIV();
        using var enc = aes.CreateEncryptor();
        var data = Encoding.UTF8.GetBytes(xml);
        aes.GenerateIV();
        using var enc = aes.CreateEncryptor();
        var data = Encoding.UTF8.GetBytes(xml);
        return [.. aes.IV, .. enc.TransformFinalBlock(data, 0, data.Length)];
    }
}
        var env = new XDocument(new XElement(SoapEnv + "Envelope",
            new XAttribute(XNamespace.Xmlns + "soapenv", SoapEnv),
            new XAttribute(XNamespace.Xmlns + "np", Np), new XElement(SoapEnv + "Body", op)));
        using var content = new StringContent(env.ToString(), Encoding.UTF8, "text/xml");
        content.Headers.ContentType = new MediaTypeHeaderValue("text/xml") { CharSet = "utf-8" };
        using var resp = await httpClient.PostAsync("/mock", content, ct);
        var xml = await resp.Content.ReadAsStringAsync(ct);
        var fault = XDocument.Parse(xml).Descendants(SoapEnv + "Fault").FirstOrDefault();
        if (fault is not null) throw new InvalidOperationException(fault.Element("faultstring")?.Value ?? "SOAP Fault");
        return xml;
    }

    public static byte[] EncryptAes256(string xml, string pass)
    {
        using var aes = Aes.Create();
        aes.Key = SHA256.HashData(Encoding.UTF8.GetBytes(pass));
        aes.GenerateIV();
        using var enc = aes.CreateEncryptor();
        var data = Encoding.UTF8.GetBytes(xml);
        return [.. aes.IV, .. enc.TransformFinalBlock(data, 0, data.Length)];
    }
}
