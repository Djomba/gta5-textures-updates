namespace AdvocateHelperOverlay;

public sealed class LawItem
{
    public string Article { get; set; } = "";
    public string Title { get; set; } = "";
    public string Description { get; set; } = "";

    /// <summary>
    /// low | dangerous | high
    /// </summary>
    public string Severity { get; set; } = "low";

    public int Bail { get; set; }
}
