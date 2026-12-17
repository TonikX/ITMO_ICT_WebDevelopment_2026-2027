namespace HotelAdminBoard.DTO;

public class RoomDto
{
    public int Id { get; set; }
    public string Number { get; set; } = string.Empty;
    public int FloorNumber { get; set; }
    public int PhoneNumber { get; set; }
    public string RoomTypeName { get; set; } = string.Empty;
    public int Capacity { get; set; }
    public decimal DailyFee { get; set; }
}