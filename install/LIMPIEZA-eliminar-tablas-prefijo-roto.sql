-- ================================================================
--  LIMPIEZA - ELIMINAR LAS TABLAS BASURA DE LA IMPORTACION FALLIDA
--  AstroIO v7.58 - ahora funciona aunque el panel izquierdo de
--  phpMyAdmin tenga otra base seleccionada: los DROP llevan
--  xnova_db delante. Si tu base se llama distinto, cambia el
--  nombre en las lineas de abajo.
-- 
--  QUE PASO: astroio_install_full.sql usa placeholders que solo sustituye
--  el instalador del juego. Al importarlo a mano, phpMyAdmin creo tablas
--  con nombre literal %PREFIX%xxx (basura) y aborto en el INSERT final.
-- 
--  ESTE ARCHIVO borra SOLO esas tablas con nombre %PREFIX%xxx. NO toca las
--  tablas reales del juego (uni1_xxx ni uni2_xxx). Es seguro ejecutarlo
--  tantas veces como quieras (IF EXISTS).
-- 
--  COMO USAR: phpMyAdmin -> tu base de datos del juego -> Importar ->
--  este archivo -> Continuar.
-- ================================================================

DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%achievements_catalog`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%achievements_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%admin_bank_accounts`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%admin_bank_data`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%admin_bank_movements`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%admin_bank_transfers`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%aks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_bank`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_bank_bonuses`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_bank_daily`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_bank_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_bank_tesorero_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_ranks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_request`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_talent_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_talent_points`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%alliance_talent_ranks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%asteroids`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%banned`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%boosters`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%bp_config`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%bp_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%bp_users`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%buddy`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%buddy_request`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%bug_categories`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%bug_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%bug_reports`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%chat_bans`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%chat_invitations`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%chat_messages`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%chat_online`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%clima_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%clima_planeta`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%climas`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%config`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%container_history`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%container_loot`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%cronjobs`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%cronjobs_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%diplo`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%discord_oauth`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%events`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%events_history`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%events_rotation`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%faction_bonuses`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%faction_buff_pool`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%faction_daily_rotation`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%faction_global_contributions`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%faction_global_missions`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%faction_missions`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%faction_missions_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%factions`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%fleet_event`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%fleets`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%fleettools_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%gamedu`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%gamedu_config`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%gamedu_tokens`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%improvements_catalog`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%improvements_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%improvements_seasons`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%log_fleets`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%lostpassword`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%lottery_config`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%lottery_draws`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%lottery_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%lottery_percentages`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%lottery_tickets`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%market_fund`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%market_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%market_offers`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%market_stats`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%messages`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%mistic_items`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%multi`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%news`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%notes`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%planets`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_achievements`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_acs_invites`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_bastion_damage`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_bastion_event`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_bastion_ghosts`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_bastion_registrations`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_bastion_waves`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_boss_damage`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_boss_event`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_boss_ghosts`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_boss_registrations`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_config`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_crisis`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_crisis_attacks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_crisis_waves`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_empire_attacks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_empire_templates`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_empires`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_ghosts`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pve_rewards`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_achievements`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_arena_attacks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_arena_players`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_arenas`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_config`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_tournament_attacks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_tournament_matches`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_tournament_players`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_tournament_rounds`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%pvp_tournaments`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%races`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%raffle_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%raffle_prizes`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%raffle_tickets`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%raffles`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%raports`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%records`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%reserves`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%session`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%shop_autosave`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%shop_items`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%shop_purchases`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%shop_templates`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%shortcuts`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%statpoints`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%system`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%tasks_catalog`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%tasks_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%ticket`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%ticket_answer`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%ticket_category`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%topkb`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%tourney`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%tourney_logs`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%tourney_participante`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%user_race_talent_points`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%user_race_talents`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_achievements`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_auth`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_bank_data`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_bank_data_requests`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_boosters`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_clima_buff`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_coord_favorites`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_events`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_faction_missions`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_fleet_presets`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_improvements_eq`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_improvements_inv`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_market`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_mistic`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_tasks`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_to_acs`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_to_extauth`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_to_topkb`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_valid`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_vip`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%users_wallet`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%vars`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%vars_rapidfire`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%vars_requriements`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_banco_historial`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_fund`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_investment_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_investments`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_referral_fund`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_stats_daily`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_tasa_historial`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_transactions`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_transfers_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%wallet_withdrawals`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%war_battles`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%war_chests`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%war_history`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%war_log`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%war_participants`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%war_points`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%war_seasons`;
DROP TABLE IF EXISTS `xnova_db`.`%PREFIX%weekend_boost`;

-- Comprobacion final: debe devolver 0. Funciona desde cualquier base.
SELECT COUNT(*) AS tablas_basura_que_quedan
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'xnova_db' AND TABLE_NAME LIKE '\%PREFIX\%%';
