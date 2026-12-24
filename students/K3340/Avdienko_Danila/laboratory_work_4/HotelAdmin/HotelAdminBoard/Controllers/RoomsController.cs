using HotelAdminBoard.Data;
using HotelAdminBoard.DTO;
using HotelAdminBoard.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace HotelAdminBoard.Controllers;

[ApiController]
[Route("api/rooms")]
public class RoomsController : ControllerBase
{
    private readonly AppDbContext _db;

    public RoomsController(AppDbContext db)
    {
        _db = db;
    }

    // гет метод для просмотра проживаний в номере за период
    [HttpGet("{roomId:int}/stays")]
    public async Task<IActionResult> GetStays(int roomId, DateOnly from, DateOnly to)
    {
        if (from == default || to == default || from > to)
        {
            return BadRequest("Укажите корректный период");
        }

        Room? room = await _db.Rooms.FindAsync(roomId);

        if (room == null)
        {
            return NotFound("Номер не найден");
        }

        // берем стэи которые пересекаются с заданным периодом
        var stays = await _db.Stays
            .Where(stay => stay.RoomId == roomId && stay.CheckIn <= to && 
                           (stay.CheckOut == null || stay.CheckOut >= from))
            .Select(stay => new
            {
                stay.Id,
                stay.CheckIn,
                stay.CheckOut,
                stay.DepartureCity,
                Guest = new GuestDto
                {
                    Id = stay.Guest.Id,
                    PassportNumber = stay.Guest.PassportNumber,
                    FirstName = stay.Guest.FirstName,
                    LastName = stay.Guest.LastName,
                    MiddleName = stay.Guest.MiddleName,
                    ResidenceCity = stay.Guest.ResidenceCity
                }
            })
            .ToListAsync();

        return Ok(new
        {
            RoomId = room.Id,
            RoomNumber = room.Number,
            Stays = stays
        });
    }
    // метод для подсчета свободных номеров
    [HttpGet("available-count")]
    public async Task<ActionResult<int>> GetAvailableCount()
    {
        int count = await _db.Rooms.CountAsync(room => !_db.Stays.Any(stay => stay.RoomId == room.Id && stay.CheckOut == null));

        return Ok(count);
    }
    
    [HttpGet] // возвращаем список номеров для таблицы и выбора
    public async Task<ActionResult<List<RoomDto>>> GetRooms()
    {
        var rooms = await _db.Rooms
            .OrderBy(room => room.Number)
            .Select(room => new RoomDto
            {
                Id = room.Id,
                Number = room.Number,
                FloorNumber = room.FloorNumber,
                PhoneNumber = room.PhoneNumber,
                RoomTypeName = room.RoomType.Name,
                Capacity = room.RoomType.Capacity,
                DailyFee = room.RoomType.DailyFee
            })
            .ToListAsync();

        return Ok(rooms);
    }
}