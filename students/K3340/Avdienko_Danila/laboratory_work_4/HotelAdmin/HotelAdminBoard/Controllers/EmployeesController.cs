using HotelAdminBoard.Data;
using HotelAdminBoard.DTO;
using HotelAdminBoard.DTO.Requests;
using HotelAdminBoard.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace HotelAdminBoard.Controllers;

[ApiController]
[Route("api/employees")]
public class EmployeesController : ControllerBase
{
    private readonly AppDbContext _db;

    public EmployeesController(AppDbContext db)
    {
        _db = db;
    }
    
    [HttpGet] // возвращаем сотрудников вместе с датами приема и увольнения
    public async Task<ActionResult<List<EmployeeDto>>> GetEmployees()
    {
        var employees = await _db.Employees
            .OrderBy(employee => employee.LastName)
            .Select(employee => new EmployeeDto
            {
                Id = employee.Id,
                LastName = employee.LastName,
                FirstName = employee.FirstName,
                MiddleName = employee.MiddleName,
                HiredOn = employee.HiredOn,
                DismissedOn = employee.DismissedOn
            })
            .ToListAsync();

        return Ok(employees);
    }
    
    // пост метод для приема сотрудника
    [HttpPost]
    public async Task<ActionResult<EmployeeDto>> Hire(HireEmployeeRequest request)
    {
        if (string.IsNullOrWhiteSpace(request.FirstName) ||
            string.IsNullOrWhiteSpace(request.LastName) ||
            request.HiredOn == default)
        {
            return BadRequest("Укажите имя, фамилию и дату приема");
        }

        Employee employee = new Employee
        {
            FirstName = request.FirstName,
            LastName = request.LastName,
            MiddleName = request.MiddleName,
            HiredOn = request.HiredOn
        };

        // сохраняем сотрудника вместе с записью в уборщиках
        Cleaner cleaner = new Cleaner
        {
            Employee = employee
        };

        _db.Cleaners.Add(cleaner);
        await _db.SaveChangesAsync();

        EmployeeDto response = new EmployeeDto
        {
            Id = employee.Id,
            FirstName = employee.FirstName,
            LastName = employee.LastName,
            MiddleName = employee.MiddleName,
            HiredOn = employee.HiredOn,
            DismissedOn = employee.DismissedOn
        };

        return Ok(response);
    }

    // пост метод для увольнения сотрудника
    [HttpPost("{id:int}/dismiss")]
    public async Task<IActionResult> Dismiss(int id, DateRequest request)
    {
        Employee? employee = await _db.Employees.FindAsync(id);

        if (employee == null)
        {
            return NotFound("Сотрудник не найден");
        }

        if (employee.DismissedOn != null)
        {
            return Conflict("Сотрудник уже уволен");
        }

        if (request.Date < employee.HiredOn)
        {
            return BadRequest("Дата увольнения раньше даты приема");
        }

        // ставим дату увольнения, сотрудник остается в бд
        employee.DismissedOn = request.Date;
        await _db.SaveChangesAsync();

        return NoContent();
    }

    // назначаем этаж уборщику на выбранный день недели
    [HttpPatch("{id:int}/schedule")]
    public async Task<IActionResult> UpdateSchedule(int id, CleaningScheduleRequest request)
    {
        if (request.Weekday < 1 || request.Weekday > 7)
        {
            return BadRequest("день недели от 1 до 7");
        }

        Cleaner? cleaner = await _db.Cleaners
            .Include(cleaner => cleaner.Employee)
            .FirstOrDefaultAsync(cleaner => cleaner.EmployeeId == id);

        if (cleaner == null)
        {
            return NotFound("Уборщик не найден");
        }

        if (request.ValidFrom < cleaner.Employee.HiredOn ||
            request.ValidFrom >= cleaner.Employee.DismissedOn)
        {
            return BadRequest("Дата начала вне периода работы сотрудника");
        }

        bool floorExists = await _db.Rooms.AnyAsync(room =>
            room.FloorNumber == request.FloorNumber);

        if (!floorExists)
        {
            return NotFound("Этаж не найден");
        }

        CleaningSchedule? previousSchedule = await _db.CleaningSchedules
            .Where(schedule => schedule.CleanerId == id && schedule.Weekday == request.Weekday)
            .OrderByDescending(schedule => schedule.ValidFrom)
            .FirstOrDefaultAsync();

        if (previousSchedule != null && request.ValidFrom < previousSchedule.ValidFrom)
        {
            return BadRequest("Дата начала раньше последнего назначения");
        }

        if (previousSchedule != null && request.ValidFrom == previousSchedule.ValidFrom)
        {
            previousSchedule.FloorNumber = request.FloorNumber;
        }
        else
        {
            // закрываем прошлое назначение перед началом нового
            if (previousSchedule != null &&
                (previousSchedule.ValidTo == null || previousSchedule.ValidTo >= request.ValidFrom))
            {
                previousSchedule.ValidTo = request.ValidFrom.AddDays(-1);
            }

            CleaningSchedule schedule = new CleaningSchedule
            {
                CleanerId = id,
                FloorNumber = request.FloorNumber,
                Weekday = request.Weekday,
                ValidFrom = request.ValidFrom
            };

            _db.CleaningSchedules.Add(schedule);
        }

        await _db.SaveChangesAsync();

        return NoContent();
    }
    [HttpGet("{id:int}/schedule")] // возвращаем расписание выбранного сотрудника
    public async Task<IActionResult> GetSchedule(int id)
    {
        var schedules = await _db.CleaningSchedules
            .Where(schedule => schedule.CleanerId == id)
            .OrderBy(schedule => schedule.Weekday)
            .ThenByDescending(schedule => schedule.ValidFrom)
            .Select(schedule => new
            {
                schedule.Id,
                schedule.Weekday,
                schedule.FloorNumber,
                schedule.ValidFrom,
                schedule.ValidTo
            })
            .ToListAsync();

        return Ok(schedules);
    }
}