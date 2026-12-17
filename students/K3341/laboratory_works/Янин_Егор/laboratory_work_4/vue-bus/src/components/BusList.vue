<template>
    <v-container class="py-8">
        <v-row>
            <v-col>
                <v-text-field
                    v-model="numberFilter"
                    label="Поиск по регистрационному номеру"
                    clearable
                ></v-text-field>
            </v-col>
            <v-col>
                <v-select
                    v-model="typeFilter"
                    :items="busTypes"
                    item-title="name"
                    item-value="id"
                    label="Тип автобуса"
                    clearable
                ></v-select>
            </v-col>
        </v-row>
        <v-list lines="one">
        <v-list-item
            v-for="bus in filteredBuses"
            :key="bus.id"
            :to="{ name: 'BusDetails', params: { id: bus.id } }"
            :title="`Автобус ${bus.registration_number}`"
            :subtitle="`Тип автобуса: ${busTypeName(bus.bus_type)}`"
        ></v-list-item>
        </v-list>

    </v-container>
</template>

<script>
export default {
    name: 'BusList',
    props: {
        buses: {
            type: Array,
            required: true
        },
        busTypes: {
            type: Array,
            required: true
        }
    },
    data() {
        return {
            numberFilter: '',
            typeFilter: null,
        };
    },
    computed: {
        filteredBuses() {
            const search = (this.numberFilter || '').trim().toLocaleLowerCase();
            return this.buses.filter((bus) => {
                const busTypeId = typeof bus.bus_type === 'object'
                    ? bus.bus_type?.id
                    : bus.bus_type;
                const matchesNumber = !search || [
                    bus.registration_number,
                ].some((value) => (value || '').toLocaleLowerCase().includes(search));
                const matchesType = this.typeFilter === null
                    || String(busTypeId) === String(this.typeFilter);

                return matchesNumber && matchesType;
            });
        }
    },
    methods: {
        busTypeName(busType) {
            if (!busType) return '';
            const typeId = typeof busType === 'object' ? busType.id : busType;
            const type = this.busTypes.find((t) => String(t.id) === String(typeId));
            return type ? type.name : '';
        }
    }
}
</script>