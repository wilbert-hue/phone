import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatNumber(value: number, decimals: number = 2): string {
  return value.toFixed(decimals)
}

/** Fixed period for CAGR and mean share % in comparison table */
export const METRIC_YEARS = [2026, 2027, 2028, 2029, 2030, 2031, 2032, 2033] as const
export const METRIC_START_YEAR = 2026
export const METRIC_END_YEAR = 2033

export function meanOverYears(
  timeSeries: Record<number, number>,
  years: readonly number[] = METRIC_YEARS
): number {
  if (years.length === 0) return 0
  const sum = years.reduce((acc, year) => acc + (timeSeries[year] || 0), 0)
  return sum / years.length
}

export function calculateCAGR2026To2033(timeSeries: Record<number, number>): number {
  const startVal = timeSeries[METRIC_START_YEAR] || 0
  const endVal = timeSeries[METRIC_END_YEAR] || 0
  const numYears = METRIC_END_YEAR - METRIC_START_YEAR
  if (startVal <= 0 || endVal <= 0 || numYears <= 0) return 0
  return (Math.pow(endVal / startVal, 1 / numYears) - 1) * 100
}

export function formatCurrency(value: number, currency: string = 'USD', unit: string = 'Mn'): string {
  return `${currency} ${value.toFixed(2)} ${unit}`
}

// Get currency symbol based on currency preference
export function getCurrencySymbol(currency: 'USD' | 'INR'): string {
  return currency === 'INR' ? '₹' : '$'
}

// Format unit based on currency preference
export function formatUnit(unit: string, currency: 'USD' | 'INR'): string {
  if (currency === 'INR') {
    return unit.replace('USD Million', '').replace('USD', '').replace('Million', '').trim()
  }
  return unit
}

// Format number according to Indian number system (lakhs, crores)
export function formatIndianNumber(value: number, decimals: number = 2): string {
  const absValue = Math.abs(value)
  let formatted: string
  
  if (absValue >= 10000000) {
    // Crores (1 crore = 10 million)
    formatted = (value / 10000000).toFixed(decimals) + ' Cr'
  } else if (absValue >= 100000) {
    // Lakhs (1 lakh = 100,000)
    formatted = (value / 100000).toFixed(decimals) + ' L'
  } else {
    formatted = value.toFixed(decimals)
  }
  
  return formatted
}

// Format number with Indian comma system (first 3 digits, then groups of 2)
export function formatIndianNumberWithCommas(value: number, decimals: number = 2): string {
  const parts = value.toFixed(decimals).split('.')
  const integerPart = parts[0]
  const decimalPart = parts[1]
  
  // Indian numbering: first 3 digits, then groups of 2
  let formatted = integerPart
  if (integerPart.length > 3) {
    const lastThree = integerPart.slice(-3)
    const remaining = integerPart.slice(0, -3)
    const groups = remaining.match(/.{1,2}/g) || []
    formatted = groups.join(',') + ',' + lastThree
  }
  
  return decimalPart ? `${formatted}.${decimalPart}` : formatted
}

// Format currency value based on currency preference
export function formatCurrencyValue(value: number, currency: 'USD' | 'INR', showUnit: boolean = true): string {
  if (currency === 'INR') {
    const symbol = '₹'
    // For INR, use Indian number system without "Million"
    if (value >= 10000000) {
      return `${symbol} ${formatIndianNumber(value)}${showUnit ? '' : ''}`
    } else if (value >= 100000) {
      return `${symbol} ${formatIndianNumber(value)}${showUnit ? '' : ''}`
    } else {
      return `${symbol} ${formatIndianNumberWithCommas(value)}`
    }
  } else {
    // USD: use standard formatting with Million
    const symbol = '$'
    if (value >= 1000000) {
      return `${symbol} ${(value / 1000000).toFixed(2)} Million`
    }
    return `${symbol} ${value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
  }
}

export function formatPercentage(value: number, decimals: number = 2): string {
  return `${value.toFixed(decimals)}%`
}

export function calculateGrowth(startValue: number, endValue: number): number {
  if (startValue === 0) return 0
  return ((endValue - startValue) / startValue) * 100
}

