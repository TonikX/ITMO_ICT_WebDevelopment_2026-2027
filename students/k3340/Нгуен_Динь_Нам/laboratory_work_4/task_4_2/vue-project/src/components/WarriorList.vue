
<template>
    <div v-for="warrior in warriors"
         :key="warrior.id"
         class="warrior">

        <div><strong>Имя:</strong> {{ warrior.name }}</div>
        <div><strong>Раса:</strong> {{ warrior.race }}</div>

    </div>
</template>

<script>
export default {
    props: {
        warriors: {
            type: Array,
            required: true
        }
    }
}
</script>

<style scoped>
</style>
