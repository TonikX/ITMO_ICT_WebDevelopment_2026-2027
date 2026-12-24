namespace HotelAdminBoard.DTO;

public class RoomDto
{
    public int Id { get; set; }
    public required string Number { get; set; }
    public int FloorNumber { get; set; }
    public int PhoneNumber { get; set; }
    public required string RoomTypeName { get; set; }
    public int Capacity { get; set; }
    public decimal DailyFee { get; set; }
}