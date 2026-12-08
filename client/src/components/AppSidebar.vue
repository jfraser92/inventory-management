<template>
  <div>
    <div
      class="sidebar-backdrop"
      :class="{ visible: open }"
      aria-hidden="true"
      @click="$emit('close')"
    ></div>

    <aside id="app-sidebar" class="app-sidebar" :class="{ open }">
      <div class="sidebar-brand">
        <div class="brand-mark" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 8l-9-5-9 5 9 5 9-5z" />
            <path d="M3 8v8l9 5 9-5V8" />
            <path d="M12 13v8" />
          </svg>
        </div>
        <div class="brand-text">
          <div class="brand-name" :title="t('nav.companyName')">{{ t('nav.companyName') }}</div>
          <div class="brand-subtitle" :title="t('nav.subtitle')">{{ t('nav.subtitle') }}</div>
        </div>
        <button class="sidebar-close" type="button" :aria-label="t('nav.closeMenu')" @click="$emit('close')">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
            <path d="M18 6L6 18M6 6l12 12" />
          </svg>
        </button>
      </div>

      <nav class="sidebar-nav" aria-label="Main">
        <div v-for="group in groups" :key="group.labelKey" class="nav-group">
          <div class="nav-group-label">{{ t(group.labelKey) }}</div>
          <router-link
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :active-class="item.to === '/' ? '' : 'is-active'"
            exact-active-class="is-active"
            :title="t(item.labelKey)"
          >
            <svg class="nav-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path v-for="(d, i) in item.icon" :key="i" :d="d" />
            </svg>
            <span class="nav-label">{{ t(item.labelKey) }}</span>
          </router-link>
        </div>
      </nav>

      <div class="sidebar-footer">
        <LanguageSwitcher />
        <ProfileMenu
          @show-profile-details="$emit('show-profile-details')"
          @show-tasks="$emit('show-tasks')"
        />
      </div>
    </aside>
  </div>
</template>

<script setup>
import { watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from '../composables/useI18n'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'

const props = defineProps({
  open: { type: Boolean, default: false }
})
const emit = defineEmits(['close', 'show-profile-details', 'show-tasks'])

const { t } = useI18n()
const route = useRoute()

const groups = [
  {
    labelKey: 'nav.groupOperations',
    items: [
      { to: '/', labelKey: 'nav.overview', icon: ['M3 3h7v7H3z', 'M14 3h7v7h-7z', 'M14 14h7v7h-7z', 'M3 14h7v7H3z'] },
      { to: '/inventory', labelKey: 'nav.inventory', icon: ['M21 8l-9-5-9 5 9 5 9-5z', 'M3 8v8l9 5 9-5V8', 'M12 13v8'] },
      { to: '/orders', labelKey: 'nav.orders', icon: ['M9 4h6a1 1 0 011 1v1H8V5a1 1 0 011-1z', 'M8 6H6a2 2 0 00-2 2v11a2 2 0 002 2h12a2 2 0 002-2V8a2 2 0 00-2-2h-2', 'M9 12h6', 'M9 16h6'] },
      { to: '/restocking', labelKey: 'nav.restocking', icon: ['M3 12a9 9 0 0115-6.7L21 8', 'M21 3v5h-5', 'M21 12a9 9 0 01-15 6.7L3 16', 'M3 21v-5h5'] }
    ]
  },
  {
    labelKey: 'nav.groupFinance',
    items: [
      { to: '/spending', labelKey: 'nav.finance', icon: ['M3 7a2 2 0 012-2h14a2 2 0 012 2v10a2 2 0 01-2 2H5a2 2 0 01-2-2z', 'M3 10h18', 'M16 15h2'] },
      { to: '/demand', labelKey: 'nav.demandForecast', icon: ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'] },
      { to: '/reports', labelKey: 'nav.reports', icon: ['M14 3H7a2 2 0 00-2 2v14a2 2 0 002 2h10a2 2 0 002-2V8z', 'M14 3v5h5', 'M9 13h6', 'M9 17h6'] }
    ]
  }
]

const onKeydown = (e) => {
  if (e.key === 'Escape' && props.open) emit('close')
}

onMounted(() => document.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))

watch(() => route.fullPath, () => {
  if (props.open) emit('close')
})
</script>

<style scoped>
.app-sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  width: var(--sidebar-width);
  display: flex;
  flex-direction: column;
  background: var(--sidebar-bg);
  color: var(--sidebar-text);
  overflow-y: auto;
  z-index: var(--z-sidebar);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 64px;
  flex-shrink: 0;
  padding: 0 var(--space-5);
  border-bottom: 1px solid var(--sidebar-border);
}

.brand-mark {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: var(--radius-md);
  background: var(--color-accent-500);
  color: var(--color-accent-contrast);
}

.brand-text { min-width: 0; flex: 1; }

.brand-name {
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
  color: var(--sidebar-text-active);
  line-height: 1.25;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-subtitle {
  font-size: var(--text-xs);
  color: var(--sidebar-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-close {
  display: none;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  background: transparent;
  border: none;
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
}
.sidebar-close:hover { background: var(--sidebar-item-hover); }

.sidebar-nav {
  flex: 1;
  padding: var(--space-4) var(--space-3);
}

.nav-group + .nav-group { margin-top: var(--space-5); }

.nav-group-label {
  padding: 0 var(--space-3);
  margin-bottom: var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--sidebar-text-muted);
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 40px;
  padding: 0 var(--space-3);
  margin-bottom: 2px;
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  transition: background-color var(--transition), color var(--transition);
}

.nav-item:hover {
  background: var(--sidebar-item-hover);
  color: var(--sidebar-text-active);
}

.nav-item.is-active {
  background: var(--sidebar-item-active);
  color: var(--sidebar-text-active);
}

.nav-item.is-active::before {
  content: '';
  position: absolute;
  left: calc(var(--space-3) * -1);
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: var(--radius-full);
  background: var(--color-accent-400);
}

.nav-item.is-active .nav-icon { color: var(--color-accent-300); }

.nav-icon { flex-shrink: 0; }

.nav-label {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-4) var(--space-3);
  border-top: 1px solid var(--sidebar-border);
}

/* Reused LanguageSwitcher / ProfileMenu: dark theme + upward dropdowns */
.sidebar-footer :deep(.language-switcher),
.sidebar-footer :deep(.profile-menu) { width: 100%; }

.sidebar-footer :deep(.language-button),
.sidebar-footer :deep(.profile-button) {
  width: 100%;
  background: transparent;
  border-color: var(--sidebar-border);
  color: var(--sidebar-text);
}

.sidebar-footer :deep(.language-button:hover),
.sidebar-footer :deep(.profile-button:hover) {
  background: var(--sidebar-item-hover);
  border-color: var(--sidebar-border);
}

.sidebar-footer :deep(.globe-icon),
.sidebar-footer :deep(.chevron) { color: var(--sidebar-text-muted); }

.sidebar-footer :deep(.language-label) { flex: 1; text-align: left; }

.sidebar-footer :deep(.profile-name) {
  flex: 1;
  min-width: 0;
  text-align: left;
  color: var(--sidebar-text-active);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-footer :deep(.dropdown-menu) {
  top: auto;
  bottom: calc(100% + var(--space-2));
  left: 0;
  right: 0;
  min-width: 0;
}

@media (max-width: 1024px) {
  .app-sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    transform: translateX(-100%);
    transition: transform 200ms ease;
    box-shadow: var(--shadow-lg);
  }
  .app-sidebar.open { transform: translateX(0); }
  .sidebar-close { display: inline-flex; }
}

.sidebar-backdrop { display: none; }

@media (max-width: 1024px) {
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: var(--overlay-bg);
    opacity: 0;
    pointer-events: none;
    transition: opacity 200ms ease;
    z-index: var(--z-backdrop);
  }
  .sidebar-backdrop.visible { opacity: 1; pointer-events: auto; }
}
</style>
