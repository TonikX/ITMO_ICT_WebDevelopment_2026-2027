namespace HotelAdminBoard.Models;

public class Cleaner
{
    public int EmployeeId { get; set; }
    public Employee Employee { get; set; } = null!;
}