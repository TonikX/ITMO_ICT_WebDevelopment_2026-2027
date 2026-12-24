namespace HotelAdminBoard.DTO;

public class GuestDto
{
    public int Id { get; set; }
    public required string PassportNumber { get; set; }
    public required string LastName { get; set; }
    public required string FirstName { get; set; }
    public required string? MiddleName { get; set; }
    public required string ResidenceCity { get; set; }
}