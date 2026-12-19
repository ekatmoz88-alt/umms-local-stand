using System.Xml;
using System.Xml.Serialization;

namespace PassportPaint.Common;

public sealed class PassportLayoutModel
{
    public string Title { get; set; } = string.Empty;
    public int PageNumber { get; set; } = 2;
}

public static class PixelUnitFactor
{
    public const double Px = 1.0;
    public const double Inch = 96.0;
    public const double Cm = 37.7952755905512;
    public const double Pt = 4.0 / 3.0;

    public static int CmToPx(double cm) => (int)Math.Round(cm * Cm, MidpointRounding.AwayFromZero);
    public static double PxToCm(double px) => px / Cm;
}

public static class UserLayoutProvider
{
    private static readonly XmlSerializer Serializer = new(typeof(PassportLayoutModel));
    private static readonly XmlReaderSettings SafeSettings = new() { DtdProcessing = DtdProcessing.Prohibit, XmlResolver = null };

    public static PassportLayoutModel? LoadLayout(string path)
    {
        if (!File.Exists(path)) return null;
        using var stream = File.OpenRead(path);
        using var reader = XmlReader.Create(stream, SafeSettings);
        return Serializer.Deserialize(reader) as PassportLayoutModel;
    }

    public static void SaveLayout(PassportLayoutModel model, string path)
    {
        ArgumentNullException.ThrowIfNull(model);
        using var stream = File.Create(path);
        Serializer.Serialize(stream, model);
    }
}

public static class DefaultLayoutProvider
{
    public static IReadOnlyDictionary<string, string> Layouts { get; } = new Dictionary<string, string>
    {
        ["Пустой паспорт"] = "EmptyLayout.xml",
        ["Паспорт с тестовыми данными"] = "SyntheticLayout.xml"
    };

    public static PassportLayoutModel? GetModel(string layoutFileName, string baseDir = "Common") =>
        UserLayoutProvider.LoadLayout(Path.Combine(AppContext.BaseDirectory, baseDir, layoutFileName));
}
}

public static class DefaultLayoutProvider
{
    public static IReadOnlyDictionary<string, string> Layouts { get; } = new Dictionary<string, string>
    {
        ["Пустой паспорт"] = "EmptyLayout.xml",
        ["Паспорт с тестовыми данными"] = "SyntheticLayout.xml"
    };

    public static PassportLayoutModel? GetModel(string layoutFileName, string baseDir = "Common") =>
        UserLayoutProvider.LoadLayout(Path.Combine(AppContext.BaseDirectory, baseDir, layoutFileName));
}
