import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { useToast } from '@/hooks/use-toast'
import { 
  Plus, 
  Trash2, 
  RefreshCw, 
  Wallet, 
  TrendingUp,
  TrendingDown,
  Activity
} from 'lucide-react'

export function WalletTracker() {
  const [wallets, setWallets] = useState([])
  const [newWallet, setNewWallet] = useState('')
  const [loading, setLoading] = useState(false)
  const [statistics, setStatistics] = useState({})
  const { toast } = useToast()

  useEffect(() => {
    fetchWallets()
    fetchStatistics()
  }, [])

  const fetchWallets = async () => {
    try {
      const response = await fetch('http://localhost:5003/api/tracker/wallets')
      const data = await response.json()
      if (data.success) {
        setWallets(data.wallets || [])
      }
    } catch (error) {
      console.error('Error fetching wallets:', error)
      toast({
        title: "Error",
        description: "Failed to fetch wallets",
        variant: "destructive"
      })
    }
  }

  const fetchStatistics = async () => {
    try {
      const response = await fetch('http://localhost:5003/api/tracker/statistics')
      const data = await response.json()
      if (data.success) {
        setStatistics(data.statistics || {})
      }
    } catch (error) {
      console.error('Error fetching statistics:', error)
    }
  }

  const addWallet = async () => {
    if (!newWallet.trim()) {
      toast({
        title: "Error",
        description: "Please enter a wallet address",
        variant: "destructive"
      })
      return
    }

    if (!/^0x[a-fA-F0-9]{40}$/.test(newWallet.trim())) {
      toast({
        title: "Error",
        description: "Please enter a valid Ethereum wallet address",
        variant: "destructive"
      })
      return
    }

    setLoading(true)
    try {
      const response = await fetch('http://localhost:5003/api/tracker/wallets', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          wallet_address: newWallet.trim()
        })
      })

      const data = await response.json()
      if (data.success) {
        setNewWallet('')
        fetchWallets()
        fetchStatistics()
        toast({
          title: "Success",
          description: "Wallet added successfully"
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to add wallet",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error adding wallet:', error)
      toast({
        title: "Error",
        description: "Failed to add wallet",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const removeWallet = async (walletAddress) => {
    try {
      const response = await fetch(`http://localhost:5003/api/tracker/wallets/${walletAddress}`, {
        method: 'DELETE'
      })

      const data = await response.json()
      if (data.success) {
        fetchWallets()
        fetchStatistics()
        toast({
          title: "Success",
          description: "Wallet removed successfully"
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to remove wallet",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error removing wallet:', error)
      toast({
        title: "Error",
        description: "Failed to remove wallet",
        variant: "destructive"
      })
    }
  }

  const toggleWallet = async (walletAddress, isActive) => {
    try {
      const response = await fetch(`http://localhost:5003/api/tracker/wallets/${walletAddress}/toggle`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          is_active: isActive
        })
      })

      const data = await response.json()
      if (data.success) {
        fetchWallets()
        fetchStatistics()
        toast({
          title: "Success",
          description: `Wallet ${isActive ? 'enabled' : 'disabled'} successfully`
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to update wallet",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error toggling wallet:', error)
      toast({
        title: "Error",
        description: "Failed to update wallet",
        variant: "destructive"
      })
    }
  }

  const formatWalletAddress = (address) => {
    return `${address.slice(0, 6)}...${address.slice(-4)}`
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString()
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-foreground">Wallet Tracker</h2>
          <p className="text-muted-foreground">Monitor smart money wallet activities</p>
        </div>
        <Button onClick={fetchWallets} disabled={loading}>
          <RefreshCw className={`w-4 h-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Total Wallets
            </CardTitle>
            <Wallet className="w-5 h-5 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.total_wallets || 0}</div>
            <p className="text-xs text-muted-foreground">Tracked addresses</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Active Wallets
            </CardTitle>
            <Activity className="w-5 h-5 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.active_wallets || 0}</div>
            <p className="text-xs text-muted-foreground">Currently monitoring</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Recent Activity
            </CardTitle>
            <TrendingUp className="w-5 h-5 text-purple-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.recent_positions || 0}</div>
            <p className="text-xs text-muted-foreground">Last 24 hours</p>
          </CardContent>
        </Card>
      </div>

      {/* Add Wallet */}
      <Card>
        <CardHeader>
          <CardTitle>Add New Wallet</CardTitle>
          <CardDescription>
            Add a new wallet address to track for trading signals
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex space-x-2">
            <Input
              placeholder="0x..."
              value={newWallet}
              onChange={(e) => setNewWallet(e.target.value)}
              className="flex-1"
            />
            <Button onClick={addWallet} disabled={loading}>
              <Plus className="w-4 h-4 mr-2" />
              Add Wallet
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Wallet List */}
      <Card>
        <CardHeader>
          <CardTitle>Tracked Wallets</CardTitle>
          <CardDescription>
            Manage your tracked wallet addresses
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {wallets.map((wallet) => (
              <div key={wallet.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center space-x-4">
                  <Badge variant="outline" className="font-mono">
                    {formatWalletAddress(wallet.wallet_address)}
                  </Badge>
                  <div className="text-sm text-muted-foreground">
                    Added: {formatDate(wallet.added_at)}
                  </div>
                  {wallet.last_checked && (
                    <div className="text-sm text-muted-foreground">
                      Last checked: {formatDate(wallet.last_checked)}
                    </div>
                  )}
                </div>
                
                <div className="flex items-center space-x-2">
                  <Switch
                    checked={wallet.is_active}
                    onCheckedChange={(checked) => toggleWallet(wallet.wallet_address, checked)}
                  />
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => removeWallet(wallet.wallet_address)}
                    className="text-red-600 hover:text-red-700"
                  >
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </div>
              </div>
            ))}
            
            {wallets.length === 0 && (
              <div className="text-center py-8 text-muted-foreground">
                No wallets tracked yet. Add a wallet address to get started.
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

