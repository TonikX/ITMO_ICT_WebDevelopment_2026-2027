namespace HotelAdminBoard.DTO;

public class EmployeeDto
{
    public int Id { get; set; }
    public required string LastName { get; set; }
    public required string FirstName { get; set; }
    public string? MiddleName { get; set; }
    public DateOnly HiredOn { get; set; }
    public DateOnly? DismissedOn { get; set; }
}