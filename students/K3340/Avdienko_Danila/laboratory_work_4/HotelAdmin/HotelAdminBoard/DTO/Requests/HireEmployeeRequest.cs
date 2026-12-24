namespace HotelAdminBoard.DTO.Requests;

public class HireEmployeeRequest
{
    public required string LastName { get; set; }
    public required string FirstName { get; set; }
    public string? MiddleName { get; set; }
    public DateOnly HiredOn { get; set; }
}