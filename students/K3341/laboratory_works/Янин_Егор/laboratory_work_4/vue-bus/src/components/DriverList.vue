<template>
    <v-container class="py-8">
        <v-row>
            <v-col>
                <v-text-field
                    v-model="nameFilter"
                    label="Поиск по имени"
                    clearable
                ></v-text-field>
            </v-col>
            <v-col>
                <v-select
                    v-model="classFilter"
                    :items="driverClasses"
                    item-title="name"
                    item-value="id"
                    label="Класс водителя"
                    clearable
                ></v-select>
            </v-col>
        </v-row>
        <v-list lines="one">
        <v-list-item
            v-for="driver in filteredDrivers"
            :key="driver.id"
            :to="{ name: 'DriverDetails', params: { id: driver.id } }"
            :title="`${driver.surname} ${driver.name} ${driver.patronymic}`"
            :subtitle="`Телефонный номер: ${driver.phone}, Класс: ${driverClassName(driver.driver_class)}`"
        ></v-list-item>
        </v-list>

    </v-container>
</template>

<script>
export default {
    name: 'DriverList',
    props: {
        drivers: {
            type: Array,
            required: true
        },
        driverClasses: {
            type: Array,
            required: true
        }
    },
    data() {
        return {
            nameFilter: '',
            classFilter: null,
        };
    },
    computed: {
        filteredDrivers() {
            const search = (this.nameFilter || '').trim().toLocaleLowerCase();
            return this.drivers.filter((driver) => {
                const driverClassId = typeof driver.driver_class === 'object'
                    ? driver.driver_class?.id
                    : driver.driver_class;
                const matchesName = !search || [
                    driver.name,
                    driver.surname,
                    driver.patronymic,
                ].some((value) => (value || '').toLocaleLowerCase().includes(search));
                const matchesClass = this.classFilter === null
                    || String(driverClassId) === String(this.classFilter);

                return matchesName && matchesClass;
            });
        }
    },
    methods: {
        driverClassName(driverClass) {
            const id = typeof driverClass === 'object' ? driverClass?.id : driverClass;
            const selectedClass = this.driverClasses.find(
                (item) => String(item.id) === String(id)
            );
            return selectedClass ? selectedClass.name : id;
        }
    }
}
</script>