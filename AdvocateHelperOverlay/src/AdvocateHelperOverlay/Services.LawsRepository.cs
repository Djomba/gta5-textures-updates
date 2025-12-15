using System.IO;
using System.Text.Json;

namespace AdvocateHelperOverlay;

public sealed class LawsRepository
{
    private readonly string _jsonPath;

    public LawsRepository(string jsonPath)
    {
        _jsonPath = jsonPath;
    }

    public List<LawItem> LoadOrSeed(Func<List<LawItem>> seedFactory)
    {
        try
        {
            if (File.Exists(_jsonPath))
            {
                var json = File.ReadAllText(_jsonPath);
                var items = JsonSerializer.Deserialize<List<LawItem>>(json, new JsonSerializerOptions
                {
                    PropertyNameCaseInsensitive = true
                });

                if (items is { Count: > 0 })
                {
                    Normalize(items);
                    return items;
                }
            }
        }
        catch
        {
            // ignore; fall back to seed
        }

        var seed = seedFactory();
        Normalize(seed);
        return seed;
    }

    public void Save(List<LawItem> items)
    {
        Normalize(items);
        var json = JsonSerializer.Serialize(items, new JsonSerializerOptions
        {
            WriteIndented = true
        });
        File.WriteAllText(_jsonPath, json);
    }

    private static void Normalize(List<LawItem> items)
    {
        foreach (var it in items)
        {
            it.Article = (it.Article ?? string.Empty).Trim();
            it.Title = (it.Title ?? string.Empty).Trim();
            it.Description = (it.Description ?? string.Empty).Trim();
            it.Severity = NormalizeSeverity(it.Severity);
        }
    }

    public static string NormalizeSeverity(string? severity)
    {
        var s = (severity ?? string.Empty).Trim().ToLowerInvariant();
        return s switch
        {
            "low" => "low",
            "dangerous" => "dangerous",
            "high" => "high",
            _ => "dangerous"
        };
    }
}
