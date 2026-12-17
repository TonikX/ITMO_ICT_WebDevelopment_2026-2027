namespace HotelAdminBoard.DTO.Requests;

public class HireEmployeeRequest
{
    public string LastName { get; set; } = string.Empty;
    public string FirstName { get; set; } = string.Empty;
    public string? MiddleName { get; set; }
    public DateOnly HiredOn { get; set; }
}