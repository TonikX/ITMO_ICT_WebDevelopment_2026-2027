namespace HotelAdminBoard.Models;

public class Guest
{
    public int Id { get; set; }
    public int? UserId { get; set; }
    public required string  PassportNumber { get; set; }
    public required string  LastName { get; set; }
    public required string  FirstName { get; set; }
    public string? MiddleName { get; set; }
    public required string  ResidenceCity { get; set; }
}