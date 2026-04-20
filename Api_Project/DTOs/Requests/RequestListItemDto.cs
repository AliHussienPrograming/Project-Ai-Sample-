namespace Api_Project.DTOs.Requests;

public class RequestListItemDto
{
    public int Id { get; set; }
    public int ContainerId { get; set; }
    public string AreaName { get; set; } = string.Empty;
    public DateTime RequestDate { get; set; }
    public string Status { get; set; } = string.Empty;
    public decimal EstimatedWeightKg { get; set; }
}
