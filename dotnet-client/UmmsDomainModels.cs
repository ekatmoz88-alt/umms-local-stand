namespace Umms.ModernClient.Models;

public sealed record UmmsPersonModel(
    int Id, string PersonId, string Name,
    DateOnly? DateOfBirth = null, DateOnly? DateOfDeath = null,
    string? PlaceOfBirth = null, string? LastIssuedDocument = null,
    bool HidingAttribute = false, DateTimeOffset Created = default);

public sealed record UmmsSignalModel(string Period, string Content, string Message, string Type);

public sealed record UmmsCaseModel(
    int Id, string UmmsCaseId, string Number,
    DateOnly? FinishDate = null, string? Status = null,
    DateOnly? StatusDate = null, string? CaseType = null);

public sealed record UmmsPreviousDocModel(
    string AuthorityCode, string DocumentType, string Series, string Number, DateOnly? IssuedDate = null);

public sealed record UmmsMaritalModel(
    string AuthorityOrgan, string Name, DateOnly? BirthDate = null,
    string? DocumentNumber = null, DateOnly? DateFrom = null, DateOnly? DateTo = null);

public sealed record UmmsDocumentOperationModel(DateOnly? Date, string Type);

public sealed record UmmsChildModel(string Name, DateOnly? BirthDate = null);

public sealed record UmmsAddressModel(
    int Id, string UmmsAddressId, string AddressType,
    DateOnly? AddressFrom = null, DateOnly? AddressTo = null,
    string? Address = null, IReadOnlyList<UmmsSignalModel>? Signals = null)
{
    public IReadOnlyList<UmmsSignalModel> Signals { get; init; } = Signals ?? [];
}

public sealed record UmmsDocumentModel(
    int Id, int DocumentId, DateOnly? Date, DateOnly? FactDate,
    string Type, string Series, string Number, string IssuerCode,
    string Issuer, string Reason, bool IsUpToDate,
    string FirstName, string? MiddleName, string LastName, string Gender,
    DateTimeOffset Created = default, bool NeedSynchronize = false,
    IReadOnlyList<UmmsDocumentOperationModel>? Operations = null,
    IReadOnlyList<UmmsChildModel>? Children = null,
    IReadOnlyList<UmmsSignalModel>? Signals = null,
    IReadOnlyList<UmmsMaritalModel>? Maritals = null,
    IReadOnlyList<UmmsPreviousDocModel>? PrevDocuments = null)
{
    public IReadOnlyList<UmmsDocumentOperationModel> Operations { get; init; } = Operations ?? [];
    public IReadOnlyList<UmmsChildModel> Children { get; init; } = Children ?? [];
    public IReadOnlyList<UmmsSignalModel> Signals { get; init; } = Signals ?? [];
    public IReadOnlyList<UmmsMaritalModel> Maritals { get; init; } = Maritals ?? [];
    public IReadOnlyList<UmmsPreviousDocModel> PrevDocuments { get; init; } = PrevDocuments ?? [];
}
