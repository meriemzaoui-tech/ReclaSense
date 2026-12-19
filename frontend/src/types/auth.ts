export type Role = 'Agent' | 'Responsable' | 'Client'

export interface User {
  id: number
  email: string
  full_name: string | null
  role: Role
}

export interface LoginResponse {
  access_token: string
  token_type: string
}
