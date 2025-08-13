import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Slider } from '@/components/ui/slider'
import { useToast } from '@/hooks/use-toast'
import { 
  Settings, 
  Play, 
  Pause, 
  TrendingUp, 
  TrendingDown,
  RefreshCw,
  Target,
  Shield,
  Clock
} from 'lucide-react'

export function SignalEngine() {
  const [config, setConfig] = useState({
    wallet_count: 5,
    time_window_min: 10,
    default_sl_percent: -2.5,
    tps_percent: [2.0, 3.5, 5.0]
  })
  const [statistics, setStatistics] = useState({})
  const [recentSignals, setRecentSignals] = useState([])
  const [loading, setLoading] = useState(false)
  const [isRunning, setIsRunning] = useState(false)
  const { toast } = useToast()

  useEffect(() => {
    fetchConfig()
    fetchStatistics()
    fetchRecentSignals()
  }, [])

  const fetchConfig = async () => {
    try {
      const response = await fetch('http://localhost:5003/api/signals/config')
      const data = await response.json()
      if (data.success) {
        setConfig(data.config)
      }
    } catch (error) {
      console.error('Error fetching config:', error)
    }
  }

  const fetchStatistics = async () => {
    try {
      const response = await fetch('http://localhost:5003/api/signals/statistics')
      const data = await response.json()
      if (data.success) {
        setStatistics(data.statistics)
      }
    } catch (error) {
      console.error('Error fetching statistics:', error)
    }
  }

  const fetchRecentSignals = async () => {
    try {
      // Mock recent signals for now
      const mockSignals = [
        {
          id: 1,
          pair: 'BTC/USDT',
          signal_type: 'LONG',
          wallets: ['0x123...abc', '0x456...def'],
          stop_loss: -2.5,
          targets: [2.0, 3.5, 5.0],
          timestamp: new Date(Date.now() - 300000).toISOString(),
          status: 'ACTIVE'
        },
        {
          id: 2,
          pair: 'ETH/USDT',
          signal_type: 'SHORT',
          wallets: ['0x789...ghi', '0xabc...123'],
          stop_loss: -2.0,
          targets: [1.5, 3.0, 4.5],
          timestamp: new Date(Date.now() - 900000).toISOString(),
          status: 'TP1_HIT'
        }
      ]
      setRecentSignals(mockSignals)
    } catch (error) {
      console.error('Error fetching recent signals:', error)
    }
  }

  const updateConfig = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:5003/api/signals/config', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(config)
      })

      const data = await response.json()
      if (data.success) {
        toast({
          title: "Success",
          description: "Configuration updated successfully"
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to update configuration",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error updating config:', error)
      toast({
        title: "Error",
        description: "Failed to update configuration",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const detectSignals = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:5003/api/signals/detect', {
        method: 'POST'
      })

      const data = await response.json()
      if (data.success) {
        fetchStatistics()
        fetchRecentSignals()
        toast({
          title: "Success",
          description: `Signal detection completed. Found ${data.signals_detected || 0} new signals.`
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to detect signals",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error detecting signals:', error)
      toast({
        title: "Error",
        description: "Failed to detect signals",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString()
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'ACTIVE': return 'bg-blue-500'
      case 'TP1_HIT':
      case 'TP2_HIT':
      case 'TP3_HIT': return 'bg-green-500'
      case 'SL_HIT': return 'bg-red-500'
      default: return 'bg-gray-500'
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-foreground">Signal Engine</h2>
          <p className="text-muted-foreground">Configure and manage trading signal detection</p>
        </div>
        <div className="flex space-x-2">
          <Button onClick={fetchRecentSignals} variant="outline">
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </Button>
          <Button onClick={detectSignals} disabled={loading}>
            <Play className="w-4 h-4 mr-2" />
            Detect Signals
          </Button>
        </div>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Total Signals
            </CardTitle>
            <TrendingUp className="w-5 h-5 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.total_signals || 0}</div>
            <p className="text-xs text-muted-foreground">All time</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Active Signals
            </CardTitle>
            <Target className="w-5 h-5 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.active_signals || 0}</div>
            <p className="text-xs text-muted-foreground">Currently active</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Success Rate
            </CardTitle>
            <Shield className="w-5 h-5 text-purple-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.success_rate || 0}%</div>
            <p className="text-xs text-muted-foreground">Win rate</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Avg. Duration
            </CardTitle>
            <Clock className="w-5 h-5 text-orange-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.avg_duration || 0}h</div>
            <p className="text-xs text-muted-foreground">Signal lifetime</p>
          </CardContent>
        </Card>
      </div>

      {/* Configuration */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Settings className="w-5 h-5 mr-2" />
            Signal Detection Configuration
          </CardTitle>
          <CardDescription>
            Adjust parameters for signal detection algorithm
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <Label htmlFor="wallet-count">Minimum Wallet Count</Label>
              <div className="px-3">
                <Slider
                  id="wallet-count"
                  min={3}
                  max={10}
                  step={1}
                  value={[config.wallet_count]}
                  onValueChange={(value) => setConfig({...config, wallet_count: value[0]})}
                  className="w-full"
                />
                <div className="flex justify-between text-sm text-muted-foreground mt-1">
                  <span>3</span>
                  <span className="font-medium">{config.wallet_count} wallets</span>
                  <span>10</span>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="time-window">Time Window (minutes)</Label>
              <div className="px-3">
                <Slider
                  id="time-window"
                  min={5}
                  max={30}
                  step={5}
                  value={[config.time_window_min]}
                  onValueChange={(value) => setConfig({...config, time_window_min: value[0]})}
                  className="w-full"
                />
                <div className="flex justify-between text-sm text-muted-foreground mt-1">
                  <span>5</span>
                  <span className="font-medium">{config.time_window_min} min</span>
                  <span>30</span>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="stop-loss">Stop Loss (%)</Label>
              <Input
                id="stop-loss"
                type="number"
                step="0.1"
                value={config.default_sl_percent}
                onChange={(e) => setConfig({...config, default_sl_percent: parseFloat(e.target.value)})}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="targets">Take Profit Targets (%)</Label>
              <div className="flex space-x-2">
                {config.tps_percent.map((tp, index) => (
                  <Input
                    key={index}
                    type="number"
                    step="0.1"
                    value={tp}
                    onChange={(e) => {
                      const newTargets = [...config.tps_percent]
                      newTargets[index] = parseFloat(e.target.value)
                      setConfig({...config, tps_percent: newTargets})
                    }}
                    className="w-20"
                  />
                ))}
              </div>
            </div>
          </div>

          <Button onClick={updateConfig} disabled={loading}>
            <Settings className="w-4 h-4 mr-2" />
            Update Configuration
          </Button>
        </CardContent>
      </Card>

      {/* Recent Signals */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Signals</CardTitle>
          <CardDescription>
            Latest signals generated by the detection engine
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {recentSignals.map((signal) => (
              <div key={signal.id} className="p-4 border rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline" className="font-mono">
                      {signal.pair}
                    </Badge>
                    <Badge variant={signal.signal_type === 'LONG' ? 'default' : 'secondary'}>
                      {signal.signal_type}
                    </Badge>
                    <Badge className={`${getStatusColor(signal.status)} text-white`}>
                      {signal.status}
                    </Badge>
                  </div>
                  <div className="text-sm text-muted-foreground">
                    {formatDate(signal.timestamp)}
                  </div>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                  <div>
                    <span className="text-muted-foreground">Wallets: </span>
                    <span className="font-medium">{signal.wallets.length}</span>
                  </div>
                  <div>
                    <span className="text-muted-foreground">Stop Loss: </span>
                    <span className="font-medium text-red-600">{signal.stop_loss}%</span>
                  </div>
                  <div>
                    <span className="text-muted-foreground">Targets: </span>
                    <span className="font-medium text-green-600">
                      {signal.targets.join('%, ')}%
                    </span>
                  </div>
                </div>
              </div>
            ))}
            
            {recentSignals.length === 0 && (
              <div className="text-center py-8 text-muted-foreground">
                No recent signals found. Run signal detection to generate new signals.
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

