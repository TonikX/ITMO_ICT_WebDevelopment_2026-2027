namespace HotelAdminBoard.DTO.Requests;

public class CheckInRequest
{
    public string PassportNumber { get; set; } = string.Empty;
    public string LastName { get; set; } = string.Empty;
    public string FirstName { get; set; } = string.Empty;
    public string? MiddleName { get; set; }
    public string ResidenceCity { get; set; } = string.Empty;
    public int RoomId { get; set; }
    public string DepartureCity { get; set; } = string.Empty;
    public DateOnly CheckIn { get; set; }
}