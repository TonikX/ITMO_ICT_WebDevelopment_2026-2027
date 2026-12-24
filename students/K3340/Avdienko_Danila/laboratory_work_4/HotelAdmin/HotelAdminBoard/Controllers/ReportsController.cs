using HotelAdminBoard.Data;
using HotelAdminBoard.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace HotelAdminBoard.Controllers;

[ApiController]
[Route("api/reports")]
public class ReportsController : ControllerBase
{
    private readonly AppDbContext _db;

    public ReportsController(AppDbContext db)
    {
        _db = db;
    }

    // гет метод для отчета за квартал текущего года
    [HttpGet("quarter")]
    public async Task<IActionResult> GetQuarterReport(int quarter)
    {
        if (quarter < 1 || quarter > 4)
        {
            return BadRequest("Укажите номер квартала от 1 до 4");
        }

        DateOnly today = DateOnly.FromDateTime(DateTime.Today);
        DateOnly quarterStart = new DateOnly(today.Year, (quarter - 1) * 3 + 1, 1); // первый день квартала
        DateOnly quarterEnd = quarterStart.AddMonths(3); // первый день следующего квартала
        DateOnly incomeEnd = today < quarterEnd ? today : quarterEnd; // считаем доход до сегодня или до конца квартала если он уже закончился

        List<Room> rooms = await _db.Rooms
            .Include(room => room.RoomType)
            .ToListAsync();

        // берем проживания которые попадают в квартал до сегодняшнего дня
        List<Stay> stays = await _db.Stays
            .Where(stay => quarterStart <= today && stay.CheckIn <= today && stay.CheckIn < quarterEnd &&
                (stay.CheckOut == null || stay.CheckOut >= quarterStart))
            .ToListAsync();

        var staysByRoom = stays.ToLookup(stay => stay.RoomId);
        var roomsReport = rooms.Select(room =>
        {
            IEnumerable<Stay> roomStays = staysByRoom[room.Id];
            HashSet<DateOnly> occupiedNights = new HashSet<DateOnly>();

            foreach (var stay in roomStays)
            {
                DateOnly start = stay.CheckIn < quarterStart ? quarterStart : stay.CheckIn; // если гость заехал до квартала считаем с начала квартала
                DateOnly end = stay.CheckOut ?? incomeEnd; // берем дату выезда, если ее нет считаем до конца квартала

                if (end > incomeEnd)
                {
                    end = incomeEnd;
                }

                for (var night = start; night < end; night = night.AddDays(1))
                {
                    occupiedNights.Add(night);
                }
            }

            return new
            {
                RoomNumber = room.Number,
                GuestCount = roomStays.Select(stay => stay.GuestId).Distinct().Count(),
                Income = occupiedNights.Count * room.RoomType.DailyFee
            };
        }).ToList();

        var floorsReport = rooms
            .GroupBy(room => room.FloorNumber)
            .Select(floor => new
            {
                FloorNumber = floor.Key,
                RoomCount = floor.Count()
            })
            .ToList();

        return Ok(new
        {
            Year = today.Year,
            Quarter = quarter,
            GuestCount = stays.Select(stay => stay.GuestId).Distinct().Count(), // считаем каждого гостя один раз за квартал
            Rooms = roomsReport,
            Floors = floorsReport,
            TotalIncome = roomsReport.Sum(room => room.Income)
        });
    }
}