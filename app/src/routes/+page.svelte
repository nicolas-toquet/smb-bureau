<script lang="ts">
	import { pb } from '$lib/pb';
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	onMount(() => {
		if (!pb.authStore.isValid) goto('/login');
	});
</script>

<div>
	<h1 class="text-2xl font-bold text-gray-900 mb-6">Tableau de bord</h1>

	<div class="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
		<div class="bg-white rounded-xl border border-gray-200 p-5">
			<p class="text-sm text-gray-500">Réunions</p>
			<p class="text-3xl font-bold text-gray-900 mt-1">—</p>
		</div>
		<div class="bg-white rounded-xl border border-gray-200 p-5">
			<p class="text-sm text-gray-500">Décisions en cours</p>
			<p class="text-3xl font-bold text-blue-600 mt-1">—</p>
		</div>
		<div class="bg-white rounded-xl border border-gray-200 p-5">
			<p class="text-sm text-gray-500">Votes en attente</p>
			<p class="text-3xl font-bold text-orange-500 mt-1">—</p>
		</div>
	</div>

	<div class="bg-white rounded-xl border border-gray-200 p-5">
		<h2 class="font-semibold text-gray-800 mb-3">Dernières décisions</h2>
		<p class="text-sm text-gray-400 italic">Aucune décision pour le moment.</p>
	</div>
</div>
