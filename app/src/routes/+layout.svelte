<script lang="ts">
	import './layout.css';
	import { page } from '$app/state';
	import { pb } from '$lib/pb';

	let { children } = $props();

	const user = $derived(pb.authStore.record);

	const navItems = [
		{ href: '/', label: 'Tableau de bord', icon: '▤' },
		{ href: '/meetings', label: 'Réunions', icon: '📋' },
		{ href: '/decisions', label: 'Décisions', icon: '✓' },
		{ href: '/members', label: 'Membres', icon: '👥' }
	];
</script>

{#if user}
	<div class="min-h-screen bg-gray-50">
		<!-- Header -->
		<header class="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
			<div class="flex items-center gap-3">
				<span class="text-blue-700 font-bold text-lg">SMB Bureau</span>
			</div>
			<div class="flex items-center gap-3">
				<span class="text-sm text-gray-600">{user.email}</span>
				<button
					onclick={() => { pb.authStore.clear(); location.href = '/login'; }}
					class="text-sm text-gray-500 hover:text-red-600 transition-colors"
				>
					Déconnexion
				</button>
			</div>
		</header>

		<div class="flex">
			<!-- Sidebar -->
			<nav class="w-56 min-h-screen bg-white border-r border-gray-200 pt-4">
				{#each navItems as item}
					<a
						href={item.href}
						class="flex items-center gap-3 px-4 py-2.5 text-sm transition-colors
							{page.url.pathname === item.href
								? 'bg-blue-50 text-blue-700 font-medium border-r-2 border-blue-700'
								: 'text-gray-600 hover:bg-gray-50'}"
					>
						<span>{item.icon}</span>
						{item.label}
					</a>
				{/each}
			</nav>

			<!-- Main content -->
			<main class="flex-1 p-6">
				{@render children()}
			</main>
		</div>
	</div>
{:else}
	{@render children()}
{/if}
