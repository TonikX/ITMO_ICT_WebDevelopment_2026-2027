namespace HotelAdminBoard.DTO;

public class GuestDto
{
    public int Id { get; set; }
    public string PassportNumber { get; set; } = string.Empty;
    public string LastName { get; set; } = string.Empty;
    public string FirstName { get; set; } = string.Empty;
    public string? MiddleName { get; set; }
    public string ResidenceCity { get; set; } = string.Empty;
}