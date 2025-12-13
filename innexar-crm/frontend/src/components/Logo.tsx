'use client'

import React from 'react'

interface LogoProps {
  variant?: 'full' | 'icon' | 'compact'
  className?: string
}

export default function Logo({ variant = 'full', className = '' }: LogoProps) {
  // Dimensões baseadas no variant - ajustadas para tamanhos balanceados
  const getHeight = () => {
    switch (variant) {
      case 'icon':
        return 'h-8 w-8'
      case 'compact':
        return 'h-10 w-auto max-w-[150px]'
      default:
        return 'h-14 w-auto max-w-[240px]'
    }
  }

  return (
    <img
      src="/logo-innexar.png"
      alt="INNEXAR Logo"
      className={`${getHeight()} ${className} object-contain`}
      style={{ maxWidth: '100%', height: 'auto', maxHeight: '100%' }}
    />
  )
}
