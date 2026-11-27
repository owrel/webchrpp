import { defineStore } from "pinia";
import { computed, ref, shallowRef } from "vue";

import { SeemlessProgram } from "../api/seemless";

export type CompileOn = "first_post" | "rule" | "compile";

export interface ProgramOptions {
    name: string;
    folder: string | null;
    use_cache: boolean;
    compile_on: CompileOn;
    max_history: number;
    auto_reset_rules: boolean;
    builtin_rules_activation: boolean;
    restore_state_on_recompile: boolean;
}

export interface ProgramEntry {
    name: string;
    program: SeemlessProgram;
}

export function defaultProgramOptions(name: string): ProgramOptions {
    return {
        name,
        folder: null,
        use_cache: true,
        compile_on: "first_post",
        max_history: 50,
        auto_reset_rules: true,
        builtin_rules_activation: true,
        restore_state_on_recompile: true,
    };
}

export const useProgramsStore = defineStore("programs", () => {
    const programs = shallowRef<ProgramEntry[]>([]);
    const activeName = ref<string | null>(null);

    const active = computed<ProgramEntry | null>(() => {
        return (
            programs.value.find((entry) => entry.name === activeName.value) ??
            null
        );
    });

    function exists(name: string): boolean {
        return programs.value.some((entry) => entry.name === name);
    }

    function create(options: ProgramOptions): ProgramEntry {
        const entry: ProgramEntry = {
            name: options.name,
            program: new SeemlessProgram(
                options.name,
                options.folder,
                options.use_cache,
                options.compile_on,
                options.max_history,
                options.auto_reset_rules,
                options.builtin_rules_activation,
                options.restore_state_on_recompile,
            ),
        };

        programs.value = [...programs.value, entry];
        activeName.value = entry.name;

        return entry;
    }

    function select(name: string): void {
        activeName.value = name;
    }

    function remove(name: string): void {
        programs.value = programs.value.filter((entry) => entry.name !== name);

        if (activeName.value === name) {
            activeName.value = null;
        }
    }

    return { programs, activeName, active, exists, create, select, remove };
});
