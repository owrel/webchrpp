<template>
    <form
        class="flex h-full flex-col border-t border-zinc-200"
        @submit.prevent="submit"
    >
        <div
            class="flex shrink-0 items-center justify-between border-b border-zinc-200 px-3 py-1"
        >
            <h2
                class="text-xs font-semibold uppercase tracking-wide text-zinc-600"
            >
                Constraints
            </h2>
            <button
                type="submit"
                class="btn px-2 py-0.5"
                :disabled="!canPost || !valid"
            >
                Post
            </button>
        </div>

        <textarea
            ref="inputEl"
            v-model="text"
            spellcheck="false"
            class="min-h-0 w-full flex-1 resize-none bg-white p-3 font-mono text-sm text-zinc-900 outline-none"
            placeholder="Write `constraint(param1,)` comma separated..."
            @input="updatePrefix"
            @keydown="onKeydown"
            @keyup="updatePrefix"
            @click="updatePrefix"
            @focus="updatePrefix"
            @blur="prefix = ''"
        />

        <ul
            v-if="suggestions.length"
            class="max-h-20 shrink-0 overflow-auto border-t border-zinc-200"
        >
            <li v-for="name in suggestions" :key="name">
                <button
                    type="button"
                    class="block w-full px-3 py-0.5 text-left font-mono text-xs text-zinc-700 hover:bg-zinc-100"
                    @mousedown.prevent="accept(name)"
                >
                    {{ name }}
                </button>
            </li>
        </ul>
        <p v-else-if="error" class="shrink-0 px-3 py-1 text-xs text-red-600">
            {{ error }}
        </p>
    </form>
</template>

<script setup lang="ts">
import { computed, nextTick, ref } from "vue";

import { parseConstraintArgs } from "@/constraints";
import type { ConstraintDefinition } from "@/constraints";

interface ParsedConstraint {
    valid: boolean;
    name: string;
    args: unknown[];
}

const props = defineProps<{
    definitions: ConstraintDefinition[];
    canPost: boolean;
}>();

const emit = defineEmits<{
    post: [postings: { name: string; args: unknown[] }[]];
}>();

const inputEl = ref<HTMLTextAreaElement | null>(null);
const text = ref("");
const prefix = ref("");

const constraintNames = computed(() =>
    props.definitions.map((definition) => definition.name),
);

const suggestions = computed(() => {
    if (prefix.value === "") {
        return [];
    }

    return constraintNames.value
        .filter(
            (name) => name !== prefix.value && name.startsWith(prefix.value),
        )
        .slice(0, 6);
});

const postings = computed(() => parsePostings(text.value));
const valid = computed(
    () =>
        postings.value.length > 0 && postings.value.every((item) => item.valid),
);

const error = computed(() => {
    if (text.value.trim() === "") {
        return "";
    }

    if (postings.value.some((item) => !item.valid)) {
        return "Invalid constraint syntax.";
    }

    return "";
});

function splitTopLevel(value: string): string[] {
    const parts: string[] = [];
    let current = "";
    let depth = 0;

    for (const char of value) {
        if (char === "(") {
            depth += 1;
        } else if (char === ")") {
            depth = Math.max(0, depth - 1);
        }

        if (char === "," && depth === 0) {
            parts.push(current);
            current = "";
            continue;
        }

        current += char;
    }

    parts.push(current);

    const trimmed: string[] = [];
    for (const part of parts) {
        if (part.trim() !== "") {
            trimmed.push(part.trim());
        }
    }

    return trimmed;
}

function parsePostings(value: string): ParsedConstraint[] {
    if (value.trim() === "") {
        return [];
    }

    const parsed: ParsedConstraint[] = [];

    for (const part of splitTopLevel(value)) {
        const match = /^([A-Za-z_][A-Za-z0-9_]*)\s*(?:\(([\s\S]*)\))?$/.exec(
            part,
        );

        if (match === null) {
            parsed.push({ valid: false, name: "", args: [] });
            continue;
        }

        const inner = match[2] ?? "";

        parsed.push({
            valid: true,
            name: match[1],
            args: inner.trim() === "" ? [] : parseConstraintArgs(inner),
        });
    }

    return parsed;
}

function updatePrefix(): void {
    const el = inputEl.value;

    if (el === null) {
        return;
    }

    const caret = el.selectionStart ?? 0;
    let start = caret;

    while (start > 0 && /[A-Za-z0-9_]/.test(text.value[start - 1])) {
        start -= 1;
    }

    prefix.value = text.value.slice(start, caret);
}

function accept(name: string): void {
    const el = inputEl.value;

    if (el === null) {
        return;
    }

    const caret = el.selectionStart ?? text.value.length;
    let start = caret;

    while (start > 0 && /[A-Za-z0-9_]/.test(text.value[start - 1])) {
        start -= 1;
    }

    text.value = text.value.slice(0, start) + name + text.value.slice(caret);
    prefix.value = "";

    void nextTick(() => {
        el.focus();
        el.setSelectionRange(start + name.length, start + name.length);
    });
}

function onKeydown(event: KeyboardEvent): void {
    if (event.key === "Tab" && suggestions.value.length > 0) {
        event.preventDefault();
        accept(suggestions.value[0]);
        return;
    }

    if (event.key === "Escape") {
        prefix.value = "";
        return;
    }

    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
        if (valid.value && props.canPost) {
            event.preventDefault();
            submit();
        }
    }
}

function submit(): void {
    if (!valid.value || !props.canPost) {
        return;
    }

    const payload: { name: string; args: unknown[] }[] = [];

    for (const item of postings.value) {
        payload.push({ name: item.name, args: item.args });
    }

    emit("post", payload);

    text.value = "";
    prefix.value = "";
}
</script>
