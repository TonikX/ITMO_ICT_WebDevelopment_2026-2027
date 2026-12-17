<script setup>
import { cell, status } from '../schema'
defineProps({cols:Array, rows:Array, clickable:Boolean, empty:{type:String,default:'Записей пока нет'}})
defineEmits(['select'])
</script>
<template>
  <div class="scroll">
    <table>
      <thead><tr><th v-for="[title] in cols" :key="title">{{ title }}</th><th v-if="clickable || $slots.actions">{{ clickable ? 'Просмотр' : 'Действия' }}</th></tr></thead>
      <tbody>
        <tr v-for="(row,i) in rows" :key="row.id || i" :class="{clickable}" :tabindex="clickable ? 0 : undefined" @click="clickable && $emit('select',row)" @keydown.enter.self="clickable && $emit('select',row)">
          <td v-for="[title,k,tag] in cols" :key="title">
            <span v-if="tag || k==='status'" class="tag" :class="cell(row,k)">{{ status[cell(row,k)] }}</span>
            <template v-else>{{ cell(row,k) ?? '—' }}</template>
          </td>
          <td v-if="clickable || $slots.actions" class="end"><slot name="actions" :row="row"/><span v-if="clickable" class="link">Открыть</span></td>
        </tr>
      </tbody>
    </table>
    <p v-if="!rows.length" class="empty">{{ empty }}</p>
  </div>
</template>
