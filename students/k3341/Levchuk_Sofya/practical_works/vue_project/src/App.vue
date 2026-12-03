<template>
  <main>
    <nav>
      <router-link to="/hi">
        Первый компонент
      </router-link>
      <router-link to="/warriors">
        Воины
      </router-link>
    </nav>
    <router-view />
  </main>
</template>

<style>
body { font-family: Arial, sans-serif; background: #f4f6f3; color: #25362b; }
main { max-width: 900px; margin: 40px auto; padding: 24px; background: white; border-radius: 12px; }
nav { display: flex; gap: 24px; margin-bottom: 32px; }
a { color: #286347; }
input, select, button { padding: 10px; border: 1px solid #a9b9ae; border-radius: 6px; font-size: 16px; }
button { background: #286347; color: white; cursor: pointer; }
button:disabled { opacity: 0.6; }
label { display: flex; flex-direction: column; gap: 8px; }
form { display: flex; flex-wrap: wrap; align-items: end; gap: 16px; margin: 24px 0; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 12px; border-bottom: 1px solid #dce5df; text-align: left; }
.error { color: #b3261e; white-space: pre-line; }
</style>
