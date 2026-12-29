// Junta classes. Quando duas dizem a mesma coisa, vale a última. (TailGrids, packages/cli/src/templates/utils/cn.ts)
import {clsx} from 'clsx'
import {twMerge} from 'tailwind-merge'
export const cn=(...x)=>twMerge(clsx(x))
