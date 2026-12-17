import http from './http'

export default {
  highEducationVacancies: (minSalary, maxSalary) =>
    http.get('/api/analytics/high-education-vacancies/', {
      params: { min_salary: minSalary, max_salary: maxSalary }
    }),
  activeAllowances: () => http.get('/api/analytics/active-allowances/'),
  professionsWithoutVacancies: () => http.get('/api/analytics/professions-without-vacancies/'),
  matchingVacancies: () => http.get('/api/analytics/matching-vacancies/'),
  employersOpenVacancies: () => http.get('/api/reports/employers-open-vacancies/')
}
