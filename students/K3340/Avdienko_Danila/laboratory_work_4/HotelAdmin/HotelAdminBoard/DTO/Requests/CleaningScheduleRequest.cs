namespace HotelAdminBoard.DTO.Requests;

public class CleaningScheduleRequest
{
    public int FloorNumber { get; set; }
    public int Weekday { get; set; }
    public DateOnly ValidFrom { get; set; }
}