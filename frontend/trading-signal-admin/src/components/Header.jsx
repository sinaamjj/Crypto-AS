import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { 
  Menu, 
  Sun, 
  Moon, 
  Wifi, 
  WifiOff,
  Bell,
  Settings
} from 'lucide-react'

export function Header({ sidebarOpen, setSidebarOpen, darkMode, toggleDarkMode }) {
  const [systemStatus, setSystemStatus] = useState({
    api: 'checking',
    telegram: 'checking',
    kucoin: 'checking'
  })
  const [notifications, setNotifications] = useState(0)

  useEffect(() => {
    // Check system status
    checkSystemStatus()
    
    // Set up periodic status checks
    const interval = setInterval(checkSystemStatus, 30000) // Check every 30 seconds
    
    return () => clearInterval(interval)
  }, [])

  const checkSystemStatus = async () => {
    try {
      // Check API status
      const apiResponse = await fetch('http://localhost:5003/api/signals/config')
      const apiStatus = apiResponse.ok ? 'online' : 'offline'
      
      // Check Telegram status
      const telegramResponse = await fetch('http://localhost:5003/api/telegram/config')
      const telegramData = await telegramResponse.json()
      const telegramStatus = telegramData.config?.bot_configured ? 'online' : 'offline'
      
      // Check KuCoin status
      const kucoinResponse = await fetch('http://localhost:5003/api/kucoin/price/BTC-USDT')
      const kucoinStatus = kucoinResponse.ok ? 'online' : 'offline'
      
      setSystemStatus({
        api: apiStatus,
        telegram: telegramStatus,
        kucoin: kucoinStatus
      })
    } catch (error) {
      setSystemStatus({
        api: 'offline',
        telegram: 'offline',
        kucoin: 'offline'
      })
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'online': return 'bg-green-500'
      case 'offline': return 'bg-red-500'
      case 'checking': return 'bg-yellow-500'
      default: return 'bg-gray-500'
    }
  }

  const getStatusIcon = (status) => {
    return status === 'online' ? Wifi : WifiOff
  }

  return (
    <header className="h-16 bg-card border-b border-border flex items-center justify-between px-6">
      {/* Left side */}
      <div className="flex items-center space-x-4">
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="lg:hidden"
        >
          <Menu className="w-5 h-5" />
        </Button>
        
        <div className="hidden lg:block">
          <h1 className="text-xl font-semibold text-foreground">Trading Signal System</h1>
        </div>
      </div>

      {/* Center - Status indicators */}
      <div className="flex items-center space-x-4">
        <div className="flex items-center space-x-2">
          <Badge variant="outline" className="flex items-center space-x-1">
            <div className={`w-2 h-2 rounded-full ${getStatusColor(systemStatus.api)}`} />
            <span className="text-xs">API</span>
          </Badge>
          
          <Badge variant="outline" className="flex items-center space-x-1">
            <div className={`w-2 h-2 rounded-full ${getStatusColor(systemStatus.telegram)}`} />
            <span className="text-xs">Telegram</span>
          </Badge>
          
          <Badge variant="outline" className="flex items-center space-x-1">
            <div className={`w-2 h-2 rounded-full ${getStatusColor(systemStatus.kucoin)}`} />
            <span className="text-xs">KuCoin</span>
          </Badge>
        </div>
      </div>

      {/* Right side */}
      <div className="flex items-center space-x-2">
        {/* Notifications */}
        <Button variant="ghost" size="sm" className="relative">
          <Bell className="w-5 h-5" />
          {notifications > 0 && (
            <Badge className="absolute -top-1 -right-1 w-5 h-5 p-0 flex items-center justify-center text-xs">
              {notifications}
            </Badge>
          )}
        </Button>

        {/* Theme toggle */}
        <Button
          variant="ghost"
          size="sm"
          onClick={toggleDarkMode}
          className="w-9 h-9"
        >
          {darkMode ? (
            <Sun className="w-5 h-5" />
          ) : (
            <Moon className="w-5 h-5" />
          )}
        </Button>

        {/* Settings */}
        <Button variant="ghost" size="sm" className="w-9 h-9">
          <Settings className="w-5 h-5" />
        </Button>
      </div>
    </header>
  )
}

