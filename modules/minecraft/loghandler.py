# -*- coding: utf-8 -*-

# RelayBot - Simple Relay Service, modules/minecraft/loghandler.py
#
# Copyright (C) 2023 Matthew Beeching
#
# This file is part of RelayBot.
#
# RelayBot is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# RelayBot is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with RelayBot.  If not, see <http://www.gnu.org/licenses/>.

import core.logging as _logging
import core.modules as _modules
import asyncio, re

log = _logging.log.getChild(__name__)

players = {}

class LogHandler:
	def __init__(self, loop, config, module, prot):
		self.loop = loop
		self.config = config
		self.module = module
		self.prot = prot
		self.log = log.getChildObj(self.config['name'])

		players[self.config['name']] = {}

		self.ipre = re.compile('^\[?(?P<ip>.+?)(?:%.*)?\]??$')
		self.msgcb = {
			'PLAYER_IP': self.e_player_ip,
			'PLAYER_CONNECT': self.e_player_connect,
			'PLAYER_DISCONNECT': self.e_player_disconnect,
			'PLAYER_UUID': self.e_player_uuid
			}
		self.msgre = {
			'Server thread': {
				'PLAYER_IP': [re.compile('^(?P<name>.+?)\\[/(?P<ip>.+?):(?P<port>[0-9]+?)\\] logged in with entity id.*?$')],
				'PLAYER_CONNECT': [re.compile('^(?:System chat: )?(?P<name>.+?) (?P<message>(?:\\(formerly known as .+?\\) )?joined the game)$')],
				'PLAYER_DISCONNECT': [re.compile('^(?:System chat: )?(?P<name>.+?) (?P<message>(?:\\(formerly known as .+?\\) )?left the game)$')],
				'WHITELIST_FAIL': [
					re.compile('^(?P<name>.+?) \\(/(?P<ip>.+?):(?P<port>[0-9]+?)\\) lost connection: You are not white-listed on this server!$'),
					],
				'MESSAGE': [
					re.compile('^(?:\\[Not Secure\\] )?(?P<raw><(?P<name>.+?)> (?P<message>.*?))$'),
					re.compile('^(?:\\[Not Secure\\] )?(?P<raw>\\[(?P<name>[^ ]+?)\\] (?P<message>.*?))$')
					],
				'ACTION': [re.compile('^(?:\\[Not Secure\\] )?(?P<raw>\\* (?P<name>.+?) (?P<message>.*?))$')],
				'ADVANCEMENT': [
					re.compile('^(?P<name>.+?) (?P<message>has (?:lost|just earned) the achievement \\[(?P<advancement>.*?)\\])$'),
					re.compile('^(?P<name>.+?) (?P<message>has made the advancement \\[(?P<advancement>.*?)\\])$'),
					re.compile('^(?P<name>.+?) (?P<message>has completed the challenge \\[(?P<advancement>.*?)\\])$'),
					re.compile('^(?P<name>.+?) (?P<message>has reached the goal \\[(?P<advancement>.*?)\\])$')
					],
				'DEATH': [
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was squashed by a falling anvil)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was squashed by a falling anvil while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was shot by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was shot by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was pricked to death)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) walked into a cactus while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was squished too much)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was squashed by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was roasted in dragon\'s breath)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was roasted in dragon\'s breath by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) drowned)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) drowned while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) died from dehydration)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) died from dehydration while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed by even more magic)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) blew up)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was blown up by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was blown up by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) hit the ground too hard)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) hit the ground too hard while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was squashed by a falling block)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was squashed by a falling block while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was skewered by a falling stalactite)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was skewered by a falling stalactite while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was fireballed by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was fireballed by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) went off with a bang)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) went off with a bang due to a firework fired from .*? by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) went off with a bang while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) experienced kinetic energy)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) experienced kinetic energy while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) froze to death)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was frozen to death by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) died)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) died because of .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) discovered the floor was lava)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) walked into the danger zone due to .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) went up in flames)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) walked into fire while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) suffocated in a wall)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) suffocated in a wall while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed by .*? using magic)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) tried to swim in lava)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) tried to swim in lava to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was struck by lightning)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was struck by lightning while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was smashed by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was smashed by .*? with .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed by magic)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed by magic while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was slain by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was slain by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) burned to death)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was burned to a crisp while fighting .*? wielding .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was burned to a crisp while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell out of the world)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) didn\'t want to live in the same world as .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) left the confines of this world)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) left the confines of this world while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was obliterated by a sonically-charged shriek)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was obliterated by a sonically-charged shriek while trying to escape .*? wielding .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was obliterated by a sonically-charged shriek while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was speared by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was speared by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was impaled on a stalagmite)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was impaled on a stalagmite while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) starved to death)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) starved to death while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was stung to death)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was stung to death by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was stung to death by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) died because not just the floor is lava)$'),
					re.compile('^(?:System chat: )?(?P<message>.*? showed (?P<name>[^ ]*?) that not just the floor is lava using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>.*? showed (?P<name>[^ ]*?) that not just the floor is lava)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was poked to death by a sweet berry bush)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was poked to death by a sweet berry bush while trying to escape .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed while trying to hurt .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was killed by .*? while trying to hurt .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was pummeled by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was pummeled by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was impaled by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was impaled by .*? with .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) withered away)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) withered away while fighting .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was shot by a skull from .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was shot by a skull from .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell from a high place)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell off a ladder)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell while climbing)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell off scaffolding)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell off some twisting vines)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell off some vines)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell off some weeping vines)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was doomed to fall by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was doomed to fall by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell too far and was finished by .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) fell too far and was finished by .*? using .*?)$'),
					re.compile('^(?:System chat: )?(?P<message>(?P<name>[^ ]*?) was doomed to fall)$')
					]
				},
			'User Authenticator': {
				'PLAYER_UUID': [re.compile('^UUID of player (?P<name>.+) is (?P<uuid>[-a-f0-9]+)$')]
				}
			}

	def handle_msg(self, msg):
		global players

		if not msg['thread'] in self.msgre:
			return

		thread = msg['thread']
		for event in self.msgre[thread]:
			for rec in self.msgre[thread][event]:
				match = rec.match(msg['message'])
				if match:
					if event == 'MESSAGE' and msg['level'] == 'WARN':
						break
					evt = match.groupdict()
					if event == 'PLAYER_CONNECT' or event == 'PLAYER_DISCONNECT':
						uuid = playeruuidfromname(self.config['name'], evt['name'])
						if uuid:
							evt['ip'] = players[self.config['name']][uuid]['ip']
							evt['port'] = players[self.config['name']][uuid]['port']
							evt['uuid'] = uuid
					elif event == 'PLAYER_IP':
						ipmatch = self.ipre.match(evt['ip'])
						if ipmatch:
							evt['ip'] = ipmatch.group('ip')
					elif event == 'WHITELIST_FAIL':
						uuid = playeruuidfromname(self.config['name'], evt['name'])
						if uuid:
							evt['uuid'] = uuid
						else:
							evt['uuid'] = '00000000-0000-0000-0000-000000000000'
					self.log.debug('Event "' + event + '": ' + str(evt))

					if event in self.msgcb:
						if self.msgcb[event]:
							self.log.debug('Calling callback for event "' + event + '"')
							self.msgcb[event](evt)

					_modules.send_event(self.loop, self.module, self.config['name'], self.prot, event, evt)
					break

		return

	def handle_event(self, loop, module, sender, protocol, event, data):
		global players

		if sender == self.config['name']:
			self.log.info('Handling event ' + str(event))
			if event == 'PLAYER_CONNECT':
				if not data['uuid'] in players[self.config['name']]:
					players[self.config['name']][data['uuid']] = {'name': data['name'], 'ip': data['ip'], 'port': data['port'], 'online': True}
				elif not players[self.config['name']][data['uuid']]['online']:
					players[self.config['name']][data['uuid']]['name'] = data['name']
					players[self.config['name']][data['uuid']]['ip'] = data['ip']
					players[self.config['name']][data['uuid']]['port'] = data['port']
					players[self.config['name']][data['uuid']]['online'] = True
					evt = {'name': players[self.config['name']][data['uuid']]['name'], 'uuid': data['uuid'], 'ip': players[self.config['name']][data['uuid']]['ip'], 'port': players[self.config['name']][data['uuid']]['port'], 'message': 'joined the game'}
					self.e_player_connect(evt)
			elif event == 'PLAYERS_OFFLINE':
				for uuid in players[self.config['name']]:
					if players[self.config['name']][uuid]['online']:
						evt = {'name': players[self.config['name']][uuid]['name'], 'uuid': uuid, 'ip': players[self.config['name']][uuid]['ip'], 'port': players[self.config['name']][uuid]['port'], 'message': 'left the game'}
						_modules.send_event(self.loop, self.module, self.config['name'], self.prot, 'PLAYER_DISCONNECT', evt)
						self.e_player_disconnect(evt)

	def e_player_ip(self, evt):
		global players

		uuid = playeruuidfromname(self.config['name'], evt['name'])
		if uuid:
			players[self.config['name']][uuid]['ip'] = evt['ip']
			players[self.config['name']][uuid]['port'] = evt['port']
			log.debug('Updated player "' + uuid + '": ' + str(players[self.config['name']][uuid]))

	def e_player_uuid(self, evt):
		global players

		if not evt['uuid'] in players[self.config['name']]:
			players[self.config['name']][evt['uuid']] = {'name': '', 'ip': '0.0.0.0', 'port': '', 'online': False}

		players[self.config['name']][evt['uuid']]['name'] = evt['name']
		log.debug('Cached player "' + evt['uuid'] + '": ' + str(players[self.config['name']][evt['uuid']]))

	def e_player_connect(self, evt):
		global players

		uuid = playeruuidfromname(self.config['name'], evt['name'])
		if uuid:
			players[self.config['name']][uuid]['online'] = True

	def e_player_disconnect(self, evt):
		global players

		uuid = playeruuidfromname(self.config['name'], evt['name'])
		if uuid:
			players[self.config['name']][uuid]['online'] = False

def playeruuidfromname(conf, name):
	global players
	for uuid in players[conf]:
		if players[conf][uuid]['name'] == name:
			return uuid
	return None
