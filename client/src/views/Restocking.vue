<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-row">
          <label class="budget-label" for="budget-slider">{{ t('restocking.budget') }}</label>
          <input
            id="budget-slider"
            type="range"
            class="budget-slider"
            min="0"
            :max="maxBudget"
            step="50"
            v-model.number="budget"
          />
          <span class="budget-value">{{ currencySymbol }}{{ budget.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ budget.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.recommendedCost') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ totalCost.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remainingBudget') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ remainingBudget.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</div>
        </div>
      </div>

      <div v-if="submitError" class="error">{{ submitError }}</div>

      <div v-if="submitSuccess" class="success-banner">
        {{ t('restocking.orderSuccess', {
          orderNumber: submitSuccess.order_number,
          leadTime: submitSuccess.lead_time_days,
          expectedDelivery: formatDate(submitSuccess.expected_delivery)
        }) }}
        <router-link to="/orders">{{ t('restocking.viewInOrders') }}</router-link>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommendedItems') }} ({{ items.length }})</h3>
          <button
            class="btn-primary"
            :disabled="loading || submitting || items.length === 0"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placingOrder') : t('restocking.placeOrder') }}
          </button>
        </div>
        <div v-if="items.length === 0" class="loading">{{ t('restocking.noItems') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.itemName') }}</th>
                <th>{{ t('restocking.table.category') }}</th>
                <th>{{ t('restocking.table.warehouse') }}</th>
                <th>{{ t('restocking.table.currentDemand') }}</th>
                <th>{{ t('restocking.table.forecastedDemand') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th>{{ t('restocking.table.recommendedQuantity') }}</th>
                <th>{{ t('restocking.table.unitCost') }}</th>
                <th>{{ t('restocking.table.lineTotal') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.item_sku">
                <td><strong>{{ item.item_sku }}</strong></td>
                <td>{{ translateProductName(item.item_name) }}</td>
                <td>{{ translateCategory(item.category) }}</td>
                <td>{{ translateWarehouse(item.warehouse) }}</td>
                <td>{{ item.current_demand }}</td>
                <td>{{ item.forecasted_demand }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td>{{ item.recommended_quantity }}</td>
                <td>{{ currencySymbol }}{{ item.unit_cost.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</td>
                <td><strong>{{ currencySymbol }}{{ item.line_total.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName, translateWarehouse, currentLocale } = useI18n()

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })

    const loading = ref(true)
    const error = ref(null)
    const items = ref([])
    const totalCost = ref(0)
    const remainingBudget = ref(0)
    const budget = ref(0)
    const maxBudget = ref(1000)

    const submitting = ref(false)
    const submitError = ref(null)
    const submitSuccess = ref(null)

    // Guards against the budget/filter watchers firing while the initial mount sequence is still setting defaults
    const ready = ref(false)
    let debounceTimer = null

    const { selectedLocation, selectedCategory, getCurrentFilters } = useFilters()

    // Tracks the most recently issued request so an out-of-order (stale) response from a
    // superseded call can be discarded instead of overwriting newer state
    let requestId = 0

    const loadRecommendations = async () => {
      const currentRequest = ++requestId
      try {
        loading.value = true
        error.value = null
        const filters = getCurrentFilters()
        const data = await api.getRestockRecommendations({
          budget: budget.value,
          warehouse: filters.warehouse,
          category: filters.category
        })
        if (currentRequest !== requestId) return
        items.value = data.items
        totalCost.value = data.total_cost
        remainingBudget.value = data.remaining_budget
      } catch (err) {
        if (currentRequest !== requestId) return
        error.value = 'Failed to load restock recommendations: ' + err.message
      } finally {
        if (currentRequest === requestId) loading.value = false
      }
    }

    // Debounce slider-driven refetches so dragging doesn't spam the API
    const debounceLoad = () => {
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(loadRecommendations, 350)
    }

    // Prevent a pending debounced reload from firing (and touching unmounted state) after navigating away
    onUnmounted(() => clearTimeout(debounceTimer))

    watch(budget, () => {
      if (!ready.value) return
      submitSuccess.value = null
      debounceLoad()
    })

    watch([selectedLocation, selectedCategory], () => {
      if (!ready.value) return
      submitSuccess.value = null
      loadRecommendations()
    })

    const placeOrder = async () => {
      try {
        submitting.value = true
        submitError.value = null
        submitSuccess.value = null
        const filters = getCurrentFilters()
        const order = await api.createRestockOrder({
          budget: budget.value,
          warehouse: filters.warehouse,
          category: filters.category
        })
        // Mock backend: placing a restock order does not actually deduct inventory or stock levels
        submitSuccess.value = order
      } catch (err) {
        submitError.value = err.response?.data?.detail || (t('restocking.orderError') + ': ' + err.message)
      } finally {
        submitting.value = false
      }
    }

    const translateCategory = (category) => {
      const categoryMap = {
        'Circuit Boards': t('categories.circuitBoards'),
        'Sensors': t('categories.sensors'),
        'Actuators': t('categories.actuators'),
        'Controllers': t('categories.controllers'),
        'Power Supplies': t('categories.powerSupplies')
      }
      return categoryMap[category] || category
    }

    const formatDate = (dateString) => {
      if (!dateString) return ''
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return dateString
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      return date.toLocaleDateString(locale, { year: 'numeric', month: 'short', day: 'numeric' })
    }

    onMounted(async () => {
      try {
        loading.value = true
        error.value = null
        const filters = getCurrentFilters()
        // Probe with budget=0 purely to read the budget-independent max_budget_needed used to size the slider
        const probe = await api.getRestockRecommendations({
          budget: 0,
          warehouse: filters.warehouse,
          category: filters.category
        })
        // Read once synchronously right here - no need for reactivity, so a plain local is enough
        const maxBudgetNeeded = probe.max_budget_needed || 0
        maxBudget.value = Math.max(1000, Math.ceil(maxBudgetNeeded / 500) * 500)
        budget.value = Math.round((maxBudget.value * 0.3) / 50) * 50
        await loadRecommendations()
      } catch (err) {
        error.value = 'Failed to load restock recommendations: ' + err.message
      } finally {
        loading.value = false
        ready.value = true
      }
    })

    return {
      t,
      loading,
      error,
      items,
      totalCost,
      remainingBudget,
      budget,
      maxBudget,
      submitting,
      submitError,
      submitSuccess,
      placeOrder,
      formatDate,
      currencySymbol,
      translateProductName,
      translateWarehouse,
      translateCategory
    }
  }
}
</script>

<style scoped>
.budget-card {
  margin-bottom: var(--space-5);
}

.budget-row {
  display: flex;
  align-items: center;
  gap: var(--space-5);
}

.budget-label {
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--color-text-secondary);
  flex-shrink: 0;
}

.budget-value {
  font-size: var(--text-lg);
  font-weight: var(--weight-bold);
  color: var(--color-text);
  min-width: 120px;
  text-align: right;
  flex-shrink: 0;
}

.budget-slider {
  flex: 1;
  -webkit-appearance: none;
  appearance: none;
  height: 6px;
  border-radius: var(--radius-full);
  background: var(--color-border);
  outline: none;
  cursor: pointer;
}

.budget-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: var(--color-accent-500);
  border: none;
  cursor: pointer;
  transition: box-shadow 0.15s ease;
}

.budget-slider::-moz-range-thumb {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: var(--color-accent-500);
  border: none;
  cursor: pointer;
  transition: box-shadow 0.15s ease;
}

.budget-slider:focus::-webkit-slider-thumb {
  box-shadow: var(--focus-ring-soft);
}

.budget-slider:focus::-moz-range-thumb {
  box-shadow: var(--focus-ring-soft);
}

.btn-primary {
  padding: var(--space-2) var(--space-5);
  background: var(--color-accent-500);
  border: none;
  border-radius: var(--radius-md);
  font-weight: var(--weight-medium);
  font-size: var(--text-sm);
  color: var(--color-accent-contrast);
  cursor: pointer;
  transition: all 0.15s ease;
  font-family: inherit;
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-accent-600);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.success-banner {
  background: var(--color-success-soft);
  border: 1px solid var(--color-success-border);
  color: var(--color-success-strong);
  padding: var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--text-base);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
}

.success-banner a {
  color: var(--color-success-strong);
  font-weight: var(--weight-semibold);
  text-decoration: underline;
}
</style>
