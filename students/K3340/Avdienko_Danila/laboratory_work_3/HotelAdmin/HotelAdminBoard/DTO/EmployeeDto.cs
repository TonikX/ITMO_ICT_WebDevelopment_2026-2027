namespace HotelAdminBoard.DTO;

public class EmployeeDto
{
    public int Id { get; set; }
    public string LastName { get; set; } = string.Empty;
    public string FirstName { get; set; } = string.Empty;
    public string? MiddleName { get; set; }
    public DateOnly HiredOn { get; set; }
    public DateOnly? DismissedOn { get; set; }
}