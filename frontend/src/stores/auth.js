import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', {
    state: () => ({
        user: JSON.parse(localStorage.getItem('tk_user') || 'null'),
    }),
    getters: {
        isLoggedIn: (state) => !!state.user,
        isAdmin: (state) => state.user?.role === 'admin',
        isGuru: (state) => state.user?.role === 'guru',
    },
    actions: {
        login(role, name) {
            this.user = { role, name }
            localStorage.setItem('tk_user', JSON.stringify(this.user))
        },
        logout() {
            this.user = null
            localStorage.removeItem('tk_user')
        }
    }
})
