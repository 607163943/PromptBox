import type { TagColor } from '@/data/tag'

/** 标签十色：chip 配色、色块边框与中文名称统一在此维护 */
export interface TagColorMeta {
  label: string
  chipClass: string
  /** 比 chip 底色更醒目的同色系，用作颜色菜单色块的边框 */
  swatchBorderClass: string
}

export const TAG_COLORS: Record<TagColor, TagColorMeta> = {
  default: {
    label: '默认',
    chipClass:
      'border-transparent bg-[#f1f1ef] text-[#37352f] dark:bg-[#3a3a3a] dark:text-[#e0e0e0]',
    swatchBorderClass: 'border-[#b9b7b2] dark:border-[#6b6b6b]',
  },
  gray: {
    label: '灰色',
    chipClass:
      'border-transparent bg-[#e3e2e0] text-[#37352f] dark:bg-[#464646] dark:text-[#d6d6d6]',
    swatchBorderClass: 'border-[#9b9995] dark:border-[#909090]',
  },
  brown: {
    label: '棕色',
    chipClass:
      'border-transparent bg-[#eee0da] text-[#64473a] dark:bg-[#4b3a31] dark:text-[#dcb9a5]',
    swatchBorderClass: 'border-[#8a5a44] dark:border-[#dcb9a5]',
  },
  orange: {
    label: '橙色',
    chipClass:
      'border-transparent bg-[#fadec9] text-[#d9730d] dark:bg-[#57371f] dark:text-[#f0b47d]',
    swatchBorderClass: 'border-[#d9730d] dark:border-[#f0b47d]',
  },
  yellow: {
    label: '黄色',
    chipClass:
      'border-transparent bg-[#fdecc8] text-[#cb912f] dark:bg-[#4d3e1e] dark:text-[#e8c878]',
    swatchBorderClass: 'border-[#cb912f] dark:border-[#e8c878]',
  },
  green: {
    label: '绿色',
    chipClass:
      'border-transparent bg-[#dbeddb] text-[#448361] dark:bg-[#2c4534] dark:text-[#9fd0a9]',
    swatchBorderClass: 'border-[#448361] dark:border-[#9fd0a9]',
  },
  blue: {
    label: '蓝色',
    chipClass:
      'border-transparent bg-[#ddebf1] text-[#337ea9] dark:bg-[#284351] dark:text-[#96c6de]',
    swatchBorderClass: 'border-[#337ea9] dark:border-[#96c6de]',
  },
  purple: {
    label: '紫色',
    chipClass:
      'border-transparent bg-[#eae4f2] text-[#6940a5] dark:bg-[#3d3450] dark:text-[#c8b4e2]',
    swatchBorderClass: 'border-[#6940a5] dark:border-[#c8b4e2]',
  },
  pink: {
    label: '粉色',
    chipClass:
      'border-transparent bg-[#f5e0e9] text-[#c14c8a] dark:bg-[#4b3341] dark:text-[#e4a8c4]',
    swatchBorderClass: 'border-[#c14c8a] dark:border-[#e4a8c4]',
  },
  red: {
    label: '红色',
    chipClass:
      'border-transparent bg-[#fbe4e4] text-[#d44c47] dark:bg-[#4e3230] dark:text-[#eda39c]',
    swatchBorderClass: 'border-[#d44c47] dark:border-[#eda39c]',
  },
}

/** 标签菜单中的颜色顺序，与 ascii 布局稿一致 */
export const TAG_COLOR_ORDER: TagColor[] = [
  'default',
  'gray',
  'brown',
  'orange',
  'yellow',
  'green',
  'blue',
  'purple',
  'pink',
  'red',
]
