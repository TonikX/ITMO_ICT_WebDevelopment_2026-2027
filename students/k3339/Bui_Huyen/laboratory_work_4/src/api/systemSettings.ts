import api from '@/api/http'

export interface SystemSettings {
  id: number
  zoo_name: string
  zoo_address: string
  contact_email: string
  contact_phone: string
  timezone: string
  date_format: string
  currency: string
  updated_at: string | null
}

export type SystemSettingsPayload = Omit<SystemSettings, 'id' | 'updated_at'>

export const systemSettingsApi = {
  async get(): Promise<SystemSettings> {
    const { data } = await api.get<SystemSettings>('/api/system-settings/')
    return data
  },
  async update(payload: SystemSettingsPayload): Promise<SystemSettings> {
    const { data } = await api.patch<SystemSettings>('/api/system-settings/', payload)
    return data
  },
}
