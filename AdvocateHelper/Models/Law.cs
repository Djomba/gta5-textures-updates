using System;
using System.Text.Json.Serialization;

namespace AdvocateHelper.Models
{
    public class Law
    {
        [JsonPropertyName("article")]
        public string Article { get; set; }

        [JsonPropertyName("title")]
        public string Title { get; set; }

        [JsonPropertyName("description")]
        public string Description { get; set; }

        [JsonPropertyName("severity")]
        public string Severity { get; set; } // "low", "dangerous", "high"

        [JsonPropertyName("severity_label")]
        public string SeverityLabel { get; set; }

        [JsonPropertyName("bail")]
        public int Bail { get; set; }
        
        // Helper for UI display
        [JsonIgnore]
        public string DisplaySeverityColor
        {
            get
            {
                switch (Severity.ToLower())
                {
                    case "high": return "#EF4444"; // Red
                    case "dangerous": return "#F59E0B"; // Orange/Yellow
                    case "low": return "#10B981"; // Green
                    default: return "#FFFFFF";
                }
            }
        }
    }
}