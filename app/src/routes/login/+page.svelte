<script lang="ts">
	import { pb } from '$lib/pb';
	import { goto } from '$app/navigation';

	let email = $state('');
	let password = $state('');
	let error = $state('');
	let loading = $state(false);

	async function login() {
		error = '';
		loading = true;
		try {
			await pb.collection('users').authWithPassword(email, password);
			goto('/');
		} catch {
			error = 'Email ou mot de passe incorrect.';
		} finally {
			loading = false;
		}
	}
</script>

<div class="min-h-screen bg-gray-50 flex items-center justify-center px-4">
	<div class="w-full max-w-sm bg-white rounded-2xl shadow-sm border border-gray-200 p-8">
		<div class="text-center mb-8">
			<h1 class="text-2xl font-bold text-gray-900">SMB Bureau</h1>
			<p class="text-sm text-gray-500 mt-1">Espace membres du bureau</p>
		</div>

		<form onsubmit={(e) => { e.preventDefault(); login(); }}>
			<div class="space-y-4">
				<div>
					<label class="block text-sm font-medium text-gray-700 mb-1" for="email">Email</label>
					<input
						id="email"
						type="email"
						bind:value={email}
						required
						class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
						placeholder="prenom@exemple.com"
					/>
				</div>

				<div>
					<label class="block text-sm font-medium text-gray-700 mb-1" for="password">Mot de passe</label>
					<input
						id="password"
						type="password"
						bind:value={password}
						required
						class="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
					/>
				</div>

				{#if error}
					<p class="text-sm text-red-600">{error}</p>
				{/if}

				<button
					type="submit"
					disabled={loading}
					class="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium py-2 rounded-lg text-sm transition-colors"
				>
					{loading ? 'Connexion…' : 'Se connecter'}
				</button>
			</div>
		</form>
	</div>
</div>
