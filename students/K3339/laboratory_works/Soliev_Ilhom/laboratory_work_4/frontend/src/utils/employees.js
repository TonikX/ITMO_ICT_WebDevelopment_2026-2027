import { isActiveOn } from '@/utils/format'

// Работник работает, пока у него есть договор без даты окончания или с датой в будущем.
export function activeContract(employee) {
  return employee.contracts.find((contract) => isActiveOn(contract.started_at, contract.ended_at)) || null
}

export function currentAssignments(employee) {
  return employee.cage_assignments.filter((row) => isActiveOn(row.assigned_from, row.assigned_to))
}
