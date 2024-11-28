import VoiceInputForm from '@/components/VoiceInputForm'

export default function Home() {
  return (
    <main className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="max-w-md w-full bg-white shadow-md rounded-lg p-6">
        <h1 className="text-2xl font-bold text-center mb-6">Travel Order Resolver</h1>
        <VoiceInputForm />
      </div>
    </main>
  )
}

