namespace HotelAdminBoard.Models;

public class RoomType
{
    public int Id { get; set; }
    public required string Name { get; set; }
    public int Capacity { get; set; }
    public decimal DailyFee { get; set; }
}