import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { Textarea } from '@/components/ui/textarea'
import { useToast } from '@/hooks/use-toast'
import { 
  MessageSquare, 
  Plus, 
  Trash2, 
  RefreshCw, 
  Send,
  Settings,
  CheckCircle,
  XCircle,
  AlertCircle
} from 'lucide-react'

export function TelegramBot() {
  const [config, setConfig] = useState({
    bot_configured: false,
    connection_status: { connected: false }
  })
  const [channels, setChannels] = useState([])
  const [statistics, setStatistics] = useState({})
  const [botToken, setBotToken] = useState('')
  const [newChannel, setNewChannel] = useState({
    name: '',
    chat_id: '',
    description: ''
  })
  const [loading, setLoading] = useState(false)
  const { toast } = useToast()

  useEffect(() => {
    fetchConfig()
    fetchChannels()
    fetchStatistics()
  }, [])

  const fetchConfig = async () => {
    try {
      const response = await fetch('http://localhost:5003/api/telegram/config')
      const data = await response.json()
      if (data.success) {
        setConfig(data.config)
      }
    } catch (error) {
      console.error('Error fetching config:', error)
    }
  }

  const fetchChannels = async () => {
    try {
      const response = await fetch('http://localhost:5003/api/telegram/channels')
      const data = await response.json()
      if (data.success) {
        setChannels(data.channels || [])
      }
    } catch (error) {
      console.error('Error fetching channels:', error)
    }
  }

  const fetchStatistics = async () => {
    try {
      const response = await fetch('http://localhost:5003/api/telegram/statistics')
      const data = await response.json()
      if (data.success) {
        setStatistics(data.statistics || {})
      }
    } catch (error) {
      console.error('Error fetching statistics:', error)
    }
  }

  const updateBotToken = async () => {
    if (!botToken.trim()) {
      toast({
        title: "Error",
        description: "Please enter a bot token",
        variant: "destructive"
      })
      return
    }

    setLoading(true)
    try {
      const response = await fetch('http://localhost:5003/api/telegram/config', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          bot_token: botToken.trim()
        })
      })

      const data = await response.json()
      if (data.success) {
        setBotToken('')
        fetchConfig()
        toast({
          title: "Success",
          description: "Bot token updated successfully"
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to update bot token",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error updating bot token:', error)
      toast({
        title: "Error",
        description: "Failed to update bot token",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const addChannel = async () => {
    if (!newChannel.name.trim() || !newChannel.chat_id.trim()) {
      toast({
        title: "Error",
        description: "Please enter channel name and chat ID",
        variant: "destructive"
      })
      return
    }

    setLoading(true)
    try {
      const response = await fetch('http://localhost:5003/api/telegram/channels', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(newChannel)
      })

      const data = await response.json()
      if (data.success) {
        setNewChannel({ name: '', chat_id: '', description: '' })
        fetchChannels()
        fetchStatistics()
        toast({
          title: "Success",
          description: "Channel added successfully"
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to add channel",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error adding channel:', error)
      toast({
        title: "Error",
        description: "Failed to add channel",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const removeChannel = async (chatId) => {
    try {
      const response = await fetch(`http://localhost:5003/api/telegram/channels/${encodeURIComponent(chatId)}`, {
        method: 'DELETE'
      })

      const data = await response.json()
      if (data.success) {
        fetchChannels()
        fetchStatistics()
        toast({
          title: "Success",
          description: "Channel removed successfully"
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to remove channel",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error removing channel:', error)
      toast({
        title: "Error",
        description: "Failed to remove channel",
        variant: "destructive"
      })
    }
  }

  const toggleChannel = async (chatId, isActive) => {
    try {
      const response = await fetch(`http://localhost:5003/api/telegram/channels/${encodeURIComponent(chatId)}/toggle`, {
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
        fetchChannels()
        fetchStatistics()
        toast({
          title: "Success",
          description: `Channel ${isActive ? 'enabled' : 'disabled'} successfully`
        })
      } else {
        toast({
          title: "Error",
          description: data.error || "Failed to update channel",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error toggling channel:', error)
      toast({
        title: "Error",
        description: "Failed to update channel",
        variant: "destructive"
      })
    }
  }

  const testChannel = async (chatId) => {
    setLoading(true)
    try {
      const response = await fetch(`http://localhost:5003/api/telegram/channels/${encodeURIComponent(chatId)}/test`, {
        method: 'POST'
      })

      const data = await response.json()
      if (data.success && data.result.success) {
        toast({
          title: "Success",
          description: "Test message sent successfully"
        })
      } else {
        toast({
          title: "Error",
          description: data.result?.error || "Failed to send test message",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error testing channel:', error)
      toast({
        title: "Error",
        description: "Failed to send test message",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const testConnection = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:5003/api/telegram/test-connection', {
        method: 'POST'
      })

      const data = await response.json()
      if (data.success) {
        fetchConfig()
        toast({
          title: "Success",
          description: "Bot connection test successful"
        })
      } else {
        toast({
          title: "Error",
          description: "Bot connection test failed",
          variant: "destructive"
        })
      }
    } catch (error) {
      console.error('Error testing connection:', error)
      toast({
        title: "Error",
        description: "Failed to test connection",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateString) => {
    return dateString ? new Date(dateString).toLocaleString() : 'Never'
  }

  const getConnectionStatus = () => {
    if (!config.bot_configured) {
      return { icon: XCircle, color: 'text-red-500', text: 'Not Configured' }
    }
    if (config.connection_status.connected) {
      return { icon: CheckCircle, color: 'text-green-500', text: 'Connected' }
    }
    return { icon: AlertCircle, color: 'text-yellow-500', text: 'Disconnected' }
  }

  const connectionStatus = getConnectionStatus()

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-foreground">Telegram Bot</h2>
          <p className="text-muted-foreground">Configure bot and manage broadcast channels</p>
        </div>
        <div className="flex space-x-2">
          <Button onClick={fetchChannels} variant="outline">
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </Button>
          <Button onClick={testConnection} disabled={loading || !config.bot_configured}>
            <MessageSquare className="w-4 h-4 mr-2" />
            Test Connection
          </Button>
        </div>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Bot Status
            </CardTitle>
            <connectionStatus.icon className={`w-5 h-5 ${connectionStatus.color}`} />
          </CardHeader>
          <CardContent>
            <div className={`text-lg font-bold ${connectionStatus.color}`}>
              {connectionStatus.text}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Total Channels
            </CardTitle>
            <MessageSquare className="w-5 h-5 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.total_channels || 0}</div>
            <p className="text-xs text-muted-foreground">Configured channels</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Active Channels
            </CardTitle>
            <CheckCircle className="w-5 h-5 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.active_channels || 0}</div>
            <p className="text-xs text-muted-foreground">Broadcasting enabled</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Recent Activity
            </CardTitle>
            <Send className="w-5 h-5 text-purple-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{statistics.recent_activity || 0}</div>
            <p className="text-xs text-muted-foreground">Messages sent today</p>
          </CardContent>
        </Card>
      </div>

      {/* Bot Configuration */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Settings className="w-5 h-5 mr-2" />
            Bot Configuration
          </CardTitle>
          <CardDescription>
            Configure your Telegram bot token to enable message broadcasting
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="bot-token">Bot Token</Label>
            <div className="flex space-x-2">
              <Input
                id="bot-token"
                type="password"
                placeholder="Enter your Telegram bot token..."
                value={botToken}
                onChange={(e) => setBotToken(e.target.value)}
                className="flex-1"
              />
              <Button onClick={updateBotToken} disabled={loading}>
                Update Token
              </Button>
            </div>
            <p className="text-sm text-muted-foreground">
              Get your bot token from @BotFather on Telegram
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Add Channel */}
      <Card>
        <CardHeader>
          <CardTitle>Add New Channel</CardTitle>
          <CardDescription>
            Add a new Telegram channel or group to broadcast signals
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="channel-name">Channel Name</Label>
              <Input
                id="channel-name"
                placeholder="My Trading Channel"
                value={newChannel.name}
                onChange={(e) => setNewChannel({...newChannel, name: e.target.value})}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="chat-id">Chat ID or Username</Label>
              <Input
                id="chat-id"
                placeholder="@channel_username or -1001234567890"
                value={newChannel.chat_id}
                onChange={(e) => setNewChannel({...newChannel, chat_id: e.target.value})}
              />
            </div>
          </div>
          <div className="space-y-2">
            <Label htmlFor="description">Description (Optional)</Label>
            <Textarea
              id="description"
              placeholder="Channel description..."
              value={newChannel.description}
              onChange={(e) => setNewChannel({...newChannel, description: e.target.value})}
            />
          </div>
          <Button onClick={addChannel} disabled={loading}>
            <Plus className="w-4 h-4 mr-2" />
            Add Channel
          </Button>
        </CardContent>
      </Card>

      {/* Channels List */}
      <Card>
        <CardHeader>
          <CardTitle>Configured Channels</CardTitle>
          <CardDescription>
            Manage your Telegram channels for signal broadcasting
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {channels.map((channel) => (
              <div key={channel.id} className="p-4 border rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <h3 className="font-medium">{channel.name}</h3>
                    <Badge variant="outline" className="font-mono">
                      {channel.chat_id}
                    </Badge>
                    <Badge variant={channel.is_active ? 'default' : 'secondary'}>
                      {channel.is_active ? 'Active' : 'Inactive'}
                    </Badge>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Switch
                      checked={channel.is_active}
                      onCheckedChange={(checked) => toggleChannel(channel.chat_id, checked)}
                    />
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => testChannel(channel.chat_id)}
                      disabled={loading || !config.bot_configured}
                    >
                      <Send className="w-4 h-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => removeChannel(channel.chat_id)}
                      className="text-red-600 hover:text-red-700"
                    >
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
                
                {channel.description && (
                  <p className="text-sm text-muted-foreground mb-2">{channel.description}</p>
                )}
                
                <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                  <span>Created: {formatDate(channel.created_at)}</span>
                  <span>Last message: {formatDate(channel.last_message_at)}</span>
                </div>
              </div>
            ))}
            
            {channels.length === 0 && (
              <div className="text-center py-8 text-muted-foreground">
                No channels configured yet. Add a channel to start broadcasting signals.
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

