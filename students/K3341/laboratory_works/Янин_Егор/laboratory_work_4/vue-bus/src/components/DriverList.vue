<template>
    <div class="driver-list">
        <h2>Driver List</h2>
        <ul>
            <li v-for="driver in drivers" :key="driver.id">
                {{ driver.surname }} {{ driver.name }} {{ driver.patronymic }} | {{ driver.licenseNumber }} - Класс: {{ driver.driver_class }} 
            </li>
        </ul>
    </div>
</template>

<script>
export default {
    name: 'DriverList',
    props: {
        drivers: {
            type: Array,
            required: true
        }
    }
}
</script>