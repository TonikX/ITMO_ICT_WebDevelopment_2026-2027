namespace HotelAdminBoard.DTO.Requests;

public class CheckInRequest
{
    public required string PassportNumber { get; set; }
    public required string LastName { get; set; }
    public required string FirstName { get; set; }
    public string? MiddleName { get; set; }
    public required string ResidenceCity { get; set; }
    public int RoomId { get; set; }
    public required string DepartureCity { get; set; }
    public DateOnly CheckIn { get; set; }
}