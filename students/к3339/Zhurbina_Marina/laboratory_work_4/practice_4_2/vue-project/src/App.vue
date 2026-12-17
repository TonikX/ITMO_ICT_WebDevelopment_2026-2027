<template>
  <div class="app">
    <nav>
      <RouterLink to="/hi">Hello</RouterLink>
      <RouterLink to="/warriors">Warriors</RouterLink>
    </nav>
    <router-view />
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>
