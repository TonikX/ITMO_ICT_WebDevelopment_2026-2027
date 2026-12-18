namespace HotelAdminBoard.Models;

public class CleaningSchedule
{
    public int Id { get; set; }
    public int CleanerId { get; set; }
    public int FloorNumber { get; set; }
    public int Weekday { get; set; }
    public DateOnly ValidFrom { get; set; }
    public DateOnly? ValidTo { get; set; }

    public Cleaner Cleaner { get; set; } = null!;
}