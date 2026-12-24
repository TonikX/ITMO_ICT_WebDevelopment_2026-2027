using HotelAdminBoard.Data;
using HotelAdminBoard.DTO.Requests;
using HotelAdminBoard.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace HotelAdminBoard.Controllers;

[ApiController]
[Route("api/stays")]
public class StaysController : ControllerBase
{
    private readonly AppDbContext _db;

    // передаем контекст работы с бд
    public StaysController(AppDbContext db)
    {
        _db = db;
    }

    // пост метод для заселения гостя
    [HttpPost]
    public async Task<IActionResult> CheckIn(CheckInRequest request)
    {
        if (string.IsNullOrWhiteSpace(request.PassportNumber))
        {
            return BadRequest("Укажите паспорт");
        }

        // берем номер с типом чтобы узнать вместимость
        var room = await _db.Rooms
            .Include(r => r.RoomType)
            .FirstOrDefaultAsync(r => r.Id == request.RoomId);

        if (room == null)
        {
            return NotFound("Номер не найден");
        }

        // считаем занятые места по стэям без даты выезда
        var occupiedPlaces = await _db.Stays.CountAsync(s =>
            s.RoomId == room.Id && s.CheckOut == null);

        if (occupiedPlaces >= room.RoomType.Capacity)
        {
            return Conflict("В номере нет свободных мест");
        }

        // ищем гостя по паспорту
        var passport = request.PassportNumber.Trim();
        var guest = await _db.Guests
            .FirstOrDefaultAsync(g => g.PassportNumber == passport);

        if (guest == null)
        {
            guest = new Guest
            {
                PassportNumber = passport,
                FirstName = request.FirstName,
                LastName = request.LastName,
                MiddleName = request.MiddleName,
                ResidenceCity = request.ResidenceCity
            };
        }
        else
        {
            // 1 гость - 1 активное проживание
            var alreadyCheckedIn = await _db.Stays
                .AnyAsync(s => s.GuestId == guest.Id && s.CheckOut == null);

            if (alreadyCheckedIn)
            {
                return Conflict("Гость уже заселён");
            }
        }

        var stay = new Stay
        {
            Guest = guest,
            RoomId = room.Id,
            DepartureCity = request.DepartureCity,
            CheckIn = request.CheckIn
        };

        // нового гостя сохраняем вместе со стэй
        _db.Stays.Add(stay);
        await _db.SaveChangesAsync();

        return StatusCode(StatusCodes.Status201Created, new { stay.Id });
    }

    // пост метод для выселения гостя
    [HttpPost("{id:int}/checkout")]
    public async Task<IActionResult> CheckOut(int id, DateRequest request)
    {
        // ищем стэй по id из адреса
        var stay = await _db.Stays.FindAsync(id);

        if (stay == null)
        {
            return NotFound("Проживание не найдено");
        }

        if (stay.CheckOut != null)
        {
            return Conflict("Гость уже выселен");
        }

        if (request.Date < stay.CheckIn)
        {
            return BadRequest("Дата выезда раньше даты заезда");
        }

        // закрываем стэй датой выезда
        stay.CheckOut = request.Date;
        await _db.SaveChangesAsync();

        return NoContent();
    }

    // гет метод для подсчета гостей по городу прибытия
    [HttpGet("guest-count")]
    public async Task<ActionResult<int>> GetGuestCountByCity([FromQuery] string? city)
    {
        if (string.IsNullOrWhiteSpace(city))
        {
            return BadRequest("Укажите город");
        }

        string departureCity = city.Trim();

        int count = await _db.Stays
            .Where(stay => stay.DepartureCity.Trim() == departureCity)
            .Select(stay => stay.GuestId)
            .Distinct()
            .CountAsync();

        return Ok(count);
    }

    // гет метод для поиска уборок номера гостя по дню недели
    [HttpGet("guest-cleaners")]
    public async Task<IActionResult> GetGuestCleaners(int guestId, int weekday)
    {
        if (guestId <= 0 || weekday < 1 || weekday > 7)
        {
            return BadRequest("Укажите гостя и день недели от 1 до 7");
        }

        DayOfWeek dayOfWeek = (DayOfWeek)(weekday % 7);

        var cleanings = await _db.RoomCleanings
            .Where(cleaning => cleaning.Completed && cleaning.CleaningDate.DayOfWeek == dayOfWeek)
            // берем уборки в номерах где гость жил в день уборки
            .Where(cleaning => _db.Stays.Any(stay =>
                stay.GuestId == guestId &&
                stay.RoomId == cleaning.RoomId &&
                stay.CheckIn <= cleaning.CleaningDate &&
                (stay.CheckOut == null || stay.CheckOut >= cleaning.CleaningDate)))
            .Select(cleaning => new
            {
                cleaning.CleaningDate,
                RoomNumber = cleaning.Room.Number,
                EmployeeId = cleaning.CleanerId,
                cleaning.Cleaner.Employee.FirstName,
                cleaning.Cleaner.Employee.LastName,
                cleaning.Cleaner.Employee.MiddleName
            })
            .ToListAsync();

        return Ok(cleanings);
    }

    // гет метод для поиска гостей с общими днями проживания
    [HttpGet("overlapping-guests")]
    public async Task<IActionResult> GetOverlappingGuests(int guestId, DateOnly from, DateOnly to)
    {
        if (guestId <= 0 || from == default || to == default || from > to)
        {
            return BadRequest("Укажите гостя и корректный период");
        }

        // ограничиваем проживания выбранного гостя датами запроса
        var guestPeriods = _db.Stays
            .Where(stay => stay.GuestId == guestId && stay.CheckIn <= to &&
                           (stay.CheckOut == null || stay.CheckOut >= from))
            .Select(stay => new
            {
                Start = stay.CheckIn < from ? from : stay.CheckIn,
                End = stay.CheckOut == null || stay.CheckOut > to ? to : stay.CheckOut.Value
            });

        // ищем проживания других гостей с общими днями
        var stays = await _db.Stays
            .Where(stay => stay.GuestId != guestId && guestPeriods.Any(period =>
                stay.CheckIn <= period.End &&
                (stay.CheckOut == null || stay.CheckOut >= period.Start)))
            .Select(stay => new
            {
                stay.GuestId,
                stay.Guest.FirstName,
                stay.Guest.LastName,
                stay.Guest.MiddleName,
                stay.Guest.ResidenceCity,
                stay.RoomId,
                RoomNumber = stay.Room.Number
            })
            .ToListAsync();

        // собираем по одному гостю со списком его номеров
        var guests = stays
            .GroupBy(stay => stay.GuestId)
            .Select(group =>
            {
                var firstStay = group.First();

                return new
                {
                    Id = group.Key,
                    firstStay.FirstName,
                    firstStay.LastName,
                    firstStay.MiddleName,
                    firstStay.ResidenceCity,
                    Rooms = group
                        .Select(stay => new { Id = stay.RoomId, Number = stay.RoomNumber })
                        .Distinct()
                        .ToList()
                };
            })
            .ToList();

        return Ok(guests);
    }
    
    [HttpGet] // список текущих проживаний
    public async Task<IActionResult> GetActiveStays()
    {
        var stays = await _db.Stays
            .Where(stay => stay.CheckOut == null)
            .OrderBy(stay => stay.Room.Number)
            .Select(stay => new
            {
                stay.Id,
                RoomNumber = stay.Room.Number,
                FullName = stay.Guest.LastName + " " + stay.Guest.FirstName + " " + (stay.Guest.MiddleName ?? ""),
                stay.CheckIn
            })
            .ToListAsync();

        return Ok(stays);
    }

    [HttpGet("guests")] // список гостей для выпадающего списка
    public async Task<IActionResult> GetGuests()
    {
        var guests = await _db.Guests
            .OrderBy(guest => guest.LastName)
            .Select(guest => new
            {
                guest.Id,
                FullName = guest.LastName + " " + guest.FirstName + " " + (guest.MiddleName ?? "")
            })
            .ToListAsync();

        return Ok(guests);
    }
    [HttpGet("cities")] // собираем города прибытия для выпадающего списка
    public async Task<ActionResult<List<string>>> GetCities()
    {
        var cities = await _db.Stays
            .Select(stay => stay.DepartureCity.Trim())
            .Where(city => city != "")
            .Distinct()
            .OrderBy(city => city)
            .ToListAsync();

        return Ok(cities);
    }
}