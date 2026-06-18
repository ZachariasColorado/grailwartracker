-- --------------------------------------------------------
-- Host:                         127.0.0.1
-- Server version:               11.4.2-MariaDB - mariadb.org binary distribution
-- Server OS:                    Win64
-- HeidiSQL Version:             12.6.0.6765
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

-- Dumping structure for table grailwaroverseer.campaigns
CREATE TABLE IF NOT EXISTS `campaigns` (
  `CampaignID` INTEGER NOT NULL ,
  `AdminChannelID` INTEGER NOT NULL,
  `PlayerChannelGroupID` INTEGER NOT NULL,
  `EncounterChannelGroupID` INTEGER NOT NULL,
  `GmUserID` INTEGER NOT NULL,
  `PlayerRoleID` INTEGER NOT NULL,
  `SpectatorRoleID` INTEGER NOT NULL,
  `Name` varchar(50) NOT NULL,
  PRIMARY KEY (`CampaignID` )
);

-- Data exporting was unselected.

-- Dumping structure for table grailwaroverseer.characters
CREATE TABLE IF NOT EXISTS `characters` (
  `CharacterID` INTEGER NOT NULL ,
  `Name` varchar(50) NOT NULL,
  `AvatarPath` varchar(50) DEFAULT NULL,
  `Race` varchar(50) NOT NULL,
  `Class` varchar(50) NOT NULL,
  `Strength` INTEGER NOT NULL DEFAULT 0,
  `Agility` INTEGER NOT NULL DEFAULT 0,
  `Endurance` INTEGER NOT NULL DEFAULT 0,
  `Mana` INTEGER NOT NULL DEFAULT 0,
  `Luck` INTEGER NOT NULL DEFAULT 0,
  `LocationID` INTEGER NOT NULL DEFAULT 0,
  `CampaignID` INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (`CharacterID` ),--,
  --KEY `FK_characters_locations` (`LocationID`),
  FOREIGN KEY (`LocationID`) REFERENCES `locations` (`LocationID`) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`CampaignID`) REFERENCES `campaigns` (`CampaignID`) ON DELETE CASCADE ON UPDATE CASCADE
); --ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- Data exporting was unselected.

-- Dumping structure for table grailwaroverseer.charactersinencounters
CREATE TABLE IF NOT EXISTS `charactersinencounters` (
  `CharacterID` INTEGER NOT NULL,
  `EncounterID` INTEGER NOT NULL,
  `Alias` varchar(50) DEFAULT NULL,
  `AliasAvaterPath` varchar(50) DEFAULT '',--,
  `PersonalEncounterChannelID` INTEGER DEFAULT NULL,
 --KEY `FK_charactersinencounters_characters` (`CharacterID`),
  --KEY `FK_charactersinencounters_encounters` (`EncounterID`),
  FOREIGN KEY (`CharacterID`) REFERENCES `characters` (`CharacterID`) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`EncounterID`) REFERENCES `encounters` (`EncounterID`) ON DELETE CASCADE ON UPDATE CASCADE
); --ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- Data exporting was unselected.

-- Dumping structure for table grailwaroverseer.encounters
CREATE TABLE IF NOT EXISTS `encounters` (
  `EncounterID` INTEGER NOT NULL ,
  `LocationID` INTEGER DEFAULT NULL,
  `EncounterChannelID` INTEGER DEFAULT NULL,
  PRIMARY KEY (`EncounterID` ),--,
  --KEY `FK_encounters_locations` (`LocationID`),
  --KEY `FK_encounters_campaigns` (`CampaignID`),
  --FOREIGN KEY (`CampaignID`) REFERENCES `campaigns` (`CampaignID`) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`LocationID`) REFERENCES `locations` (`LocationID`) ON DELETE CASCADE ON UPDATE CASCADE
); --ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- Data exporting was unselected.

-- Dumping structure for table grailwaroverseer.locationadjacencies
CREATE TABLE IF NOT EXISTS `locationadjacencies` (
  `Location1ID` INTEGER DEFAULT NULL,
  `Location2ID` INTEGER DEFAULT NULL,--,
  --KEY `FK_locationadjacencies_locations` (`Location1ID`),
  --KEY `FK_locationadjacencies_locations_2` (`Location2ID`),
  FOREIGN KEY (`Location1ID`) REFERENCES `locations` (`LocationID`) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`Location2ID`) REFERENCES `locations` (`LocationID`) ON DELETE CASCADE ON UPDATE CASCADE
); --ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- Data exporting was unselected.

-- Dumping structure for table grailwaroverseer.locations
CREATE TABLE IF NOT EXISTS `locations` (
  `LocationID` INTEGER NOT NULL ,
  `Name` varchar(50) NOT NULL DEFAULT '',
  `Type` INTEGER DEFAULT NULL DEFAULT NULL, --NULL=unknown, 1='District', 2='Building', 3='Shop'
  PRIMARY KEY (`LocationID` )
); --ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- Data exporting was unselected.

-- Dumping structure for table grailwaroverseer.players
CREATE TABLE IF NOT EXISTS `players` (
  `PlayerID` INTEGER NOT NULL ,
  `GmChannelID` INTEGER NOT NULL,
  `RpChannelID` INTEGER DEFAULT NULL,
  `CharacterID` INTEGER NOT NULL,
  `DiscordUserID` INTEGER NOT NULL,
  PRIMARY KEY (`PlayerID` ), --USING BTREE--,
  --KEY `FK_players_characters` (`CharacterID`),
  --CONSTRAINT `FK_players_characters`
  FOREIGN KEY (`CharacterID`) REFERENCES `characters` (`CharacterID`) ON DELETE CASCADE ON UPDATE CASCADE
); --ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- Data exporting was unselected.

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
