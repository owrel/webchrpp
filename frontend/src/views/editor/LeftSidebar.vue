<template>
    <div class="flex h-full flex-col">
        <div class="shrink-0 border-b border-zinc-200 p-3">
            <button class="btn w-full" @click="emit('create')">
                New program
            </button>
        </div>

        <div class="min-h-0 flex-1">
            <Splitpanes horizontal>
                <Pane :size="70" :min-size="20">
                    <div class="flex h-full flex-col">
                        <h2
                            class="shrink-0 border-b border-zinc-200 px-3 py-2 text-xs font-semibold uppercase tracking-wide text-zinc-600"
                        >
                            Programs
                        </h2>
                        <ul
                            v-if="programs.length"
                            class="min-h-0 flex-1 overflow-auto p-2"
                        >
                            <li
                                v-for="program in programs"
                                :key="program.name"
                                class="flex items-center gap-1"
                            >
                                <button
                                    class="flex-1 rounded px-2 py-1 text-left text-sm"
                                    :class="
                                        program.name === activeName
                                            ? 'bg-zinc-200 text-zinc-900'
                                            : 'text-zinc-600 hover:bg-zinc-100 hover:text-zinc-900'
                                    "
                                    @click="emit('select', program.name)"
                                >
                                    {{ program.name }}
                                </button>
                                <button
                                    class="rounded px-1 text-xs text-zinc-500 hover:bg-zinc-100 hover:text-red-600"
                                    :aria-label="`Delete ${program.name}`"
                                    @click="emit('delete', program.name)"
                                >
                                    ✕
                                </button>
                            </li>
                        </ul>
                        <p v-else class="p-3 text-xs text-zinc-500">
                            No programs yet.
                        </p>
                    </div>
                </Pane>

                <Pane :size="30" :min-size="15">
                    <div class="flex h-full flex-col">
                        <h2
                            class="shrink-0 border-b border-zinc-200 px-3 py-2 text-xs font-semibold uppercase tracking-wide text-zinc-600"
                        >
                            Examples
                        </h2>
                        <ul class="min-h-0 flex-1 overflow-auto p-2">
                            <li v-for="example in examples" :key="example.id">
                                <button
                                    class="w-full rounded px-2 py-1 text-left text-sm text-zinc-600 hover:bg-zinc-100 hover:text-zinc-900"
                                    @click="emit('load-example', example)"
                                >
                                    {{ example.label }}
                                </button>
                            </li>
                        </ul>
                    </div>
                </Pane>
            </Splitpanes>
        </div>
    </div>
</template>

<script setup lang="ts">
import { Pane, Splitpanes } from "splitpanes";

import { examples } from "@/examples";
import type { Example } from "@/examples";
import type { ProgramEntry } from "@/stores/programs";

defineProps<{
    programs: ProgramEntry[];
    activeName: string | null;
}>();

const emit = defineEmits<{
    create: [];
    select: [name: string];
    delete: [name: string];
    "load-example": [example: Example];
}>();
</script>
