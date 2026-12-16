
<template>
    <form @submit.prevent="createWarrior">
        <h2>Создание воина</h2>

        <label>
            Имя
            <input
                v-model="warrior.name"
                class="input"
                type="text"
                required
                maxlength="120"
            >
        </label>

        <label>
            Раса
            <select v-model="warrior.race" required>
                <option disabled value="">Выберите расу</option>
                <option value="s">student</option>
                <option value="d">developer</option>
                <option value="t">teamlead</option>
            </select>
        </label>

        <v-btn
            type="submit"
            color="primary"
            :disabled="saving"
            >
            Создать
        </v-btn>

        <p v-if="error" role="alert">{{ error }}</p>
    </form>
</template>

<script>
import axios from 'axios'

export default {
    name: 'WarriorForm',

    emits: ['created'],

    data() {
        return {
            warrior: {
                name: '',
                race: ''
            },
            saving: false,
            error: ''
        }
    },

    methods: {
        async createWarrior() {
            if (this.saving) return

            this.saving = true
            this.error = ''

            try {
                await axios.post(
                    'http://localhost:8000/warrior/create1',
                    {
                        name: this.warrior.name,
                        race: this.warrior.race
                    }
                )

                this.warrior = {
                    name: '',
                    race: ''
                }

                this.$emit('created')

            } catch (e) {
                this.error = e.response
                    ? `Ошибка ${e.response.status}: ${JSON.stringify(e.response.data)}`
                    : 'Сервер недоступен. Проверьте backend и CORS.'
            } finally {
                this.saving = false
            }
        }
    }
}
</script>

<style scoped>
</style>
