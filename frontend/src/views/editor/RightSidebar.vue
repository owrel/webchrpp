<template>
    <Splitpanes horizontal>
        <Pane :size="45" :min-size="20">
            <div class="flex h-full flex-col">
                <div
                    class="flex shrink-0 border-b border-zinc-200"
                    role="tablist"
                >
                    <button
                        role="tab"
                        :aria-selected="topTab === 'definitions'"
                        class="border-b-2 px-3 py-2 text-xs font-semibold uppercase tracking-wide"
                        :class="
                            topTab === 'definitions'
                                ? 'border-emerald-500 text-zinc-900'
                                : 'border-transparent text-zinc-500 hover:text-zinc-700'
                        "
                        @click="topTab = 'definitions'"
                    >
                        Definitions
                    </button>
                    <button
                        role="tab"
                        :aria-selected="topTab === 'trace'"
                        class="border-b-2 px-3 py-2 text-xs font-semibold uppercase tracking-wide"
                        :class="
                            topTab === 'trace'
                                ? 'border-emerald-500 text-zinc-900'
                                : 'border-transparent text-zinc-500 hover:text-zinc-700'
                        "
                        @click="topTab = 'trace'"
                    >
                        Trace
                    </button>
                </div>

                <template v-if="topTab === 'definitions'">
                    <div class="shrink-0 p-2">
                        <input
                            v-model="definitionFilter"
                            class="field w-full"
                            placeholder="Filter definitions"
                        />
                    </div>

                    <div class="min-h-0 flex-1 overflow-auto">
                        <table
                            v-if="filteredDefinitions.length"
                            class="w-full text-left text-xs"
                        >
                            <thead class="text-zinc-500">
                                <tr>
                                    <th class="px-3 py-1 font-normal">Name</th>
                                    <th class="px-3 py-1 font-normal">Types</th>
                                    <th
                                        class="px-3 py-1 text-right font-normal"
                                    >
                                        Show
                                    </th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr
                                    v-for="definition in filteredDefinitions"
                                    :key="definition.name"
                                    class="border-t border-zinc-200"
                                >
                                    <td
                                        class="px-3 py-1 font-mono text-zinc-800"
                                    >
                                        {{ definition.name }}
                                    </td>
                                    <td
                                        class="px-3 py-1 font-mono text-zinc-600"
                                    >
                                        {{
                                            definition.types.length
                                                ? definition.types.join(", ")
                                                : "—"
                                        }}
                                    </td>
                                    <td class="px-3 py-1 text-right">
                                        <input
                                            type="checkbox"
                                            :checked="
                                                !hiddenConstraints[
                                                    definition.name
                                                ]
                                            "
                                            :aria-label="`Show ${definition.name}`"
                                            @change="
                                                onVisibilityChange(
                                                    definition.name,
                                                    $event,
                                                )
                                            "
                                        />
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                        <p v-else class="p-3 text-xs text-zinc-500">
                            No definitions.
                        </p>
                    </div>
                </template>

                <template v-else>
                    <div class="min-h-0 flex-1 overflow-auto">
                        <pre
                            v-if="trace"
                            class="code whitespace-pre-wrap p-3"
                            >{{ trace }}</pre>
                        <p v-else class="p-3 text-xs text-zinc-500">
                            No trace.
                        </p>
                    </div>
                </template>
            </div>
        </Pane>

        <Pane :size="55" :min-size="20">
            <div class="flex h-full flex-col">
                <div
                    class="flex shrink-0 items-center justify-between gap-2 border-b border-zinc-200 px-3 py-1"
                >
                    <h2
                        class="text-xs font-semibold uppercase tracking-wide text-zinc-600"
                    >
                        Store
                    </h2>
                    <button
                        class="btn px-2 py-0.5"
                        :disabled="!canClear"
                        @click="emit('clear-store')"
                    >
                        Clear store
                    </button>
                </div>

                <div class="shrink-0 p-2">
                    <input
                        v-model="storeFilter"
                        class="field w-full"
                        placeholder="Filter store"
                    />
                </div>

                <div class="min-h-0 flex-1 overflow-auto">
                    <ul
                        v-if="visibleStoreEntries.length"
                        class="code space-y-1 p-3"
                    >
                        <li
                            v-for="(entry, index) in visibleStoreEntries"
                            :key="index"
                        >
                            {{ entry.text }}
                        </li>
                    </ul>
                    <p v-else class="p-3 text-xs text-zinc-500">Empty.</p>
                </div>
            </div>
        </Pane>
    </Splitpanes>
</template>

<script setup lang="ts">
import { Pane, Splitpanes } from "splitpanes";
import { computed, ref } from "vue";

import { parseConstraintInstance } from "../../constraints";
import type { ConstraintDefinition } from "../../constraints";

const props = defineProps<{
    definitions: ConstraintDefinition[];
    storeTexts: string[];
    trace: string;
    canClear: boolean;
}>();

const emit = defineEmits<{
    "clear-store": [];
}>();

const definitionFilter = ref("");
const storeFilter = ref("");
const topTab = ref<"definitions" | "trace">("definitions");
const hiddenConstraints = ref<Record<string, boolean>>({});

const filteredDefinitions = computed(() => {
    const query = definitionFilter.value.trim().toLowerCase();

    return props.definitions.filter((definition) =>
        definition.name.toLowerCase().includes(query),
    );
});

const visibleStoreEntries = computed(() => {
    const query = storeFilter.value.trim().toLowerCase();

    return props.storeTexts.map(parseConstraintInstance).filter((entry) => {
        if (hiddenConstraints.value[entry.name]) {
            return false;
        }

        return query === "" || entry.text.toLowerCase().includes(query);
    });
});

function onVisibilityChange(name: string, event: Event): void {
    const input = event.target as HTMLInputElement;

    hiddenConstraints.value = {
        ...hiddenConstraints.value,
        [name]: !input.checked,
    };
}
</script>
