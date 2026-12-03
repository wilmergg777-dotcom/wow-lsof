<?php

/**
 *  AstroIO v2.4.30 — ShowTicketPage REDIRIGE al Centro de Soporte Unificado
 *  El sistema de tickets ahora vive en game.php?page=soporte (pestaña 🛠️ Tickets).
 *  Esta clase se mantiene solo como puente para enlaces viejos: NINGÚN botón
 *  del juego apunta ya aquí. Las acciones conservan compatibilidad de datos
 *  (mismas tablas uni1_ticket / uni1_ticket_answer).
 *
 *  2Moons 
 *   by Jan-Otto Kröpke 2009-2016
 *
 * For the full copyright and license information, please view the LICENSE
 *
 * @package 2Moons
 * @author Jan-Otto Kröpke <slaver7@gmail.com>
 * @copyright 2009 Lucky
 * @copyright 2016 Jan-Otto Kröpke <slaver7@gmail.com>
 * @licence MIT
 * @version 1.8.0
 * @link https://github.com/jkroepke/2Moons
 */

class ShowTicketPage extends AbstractGamePage
{
        public static $requireModule = MODULE_SUPPORT;

        private $ticketObj;
        
        function __construct() 
        {
                parent::__construct();
                require('includes/classes/class.SupportTickets.php');
                $this->ticketObj        = new SupportTickets;
        }
        
        public function show()
        {
                /* v2.4.30 — Unificación: la lista de tickets vive en el Centro de Soporte */
                $this->redirectTo('game.php?page=soporte&tab=tickets');

                global $USER, $LNG;

                $db = Database::get();

                $sql = "SELECT t.*, COUNT(a.ticketID) as answer
                FROM %%TICKETS%% t
                INNER JOIN %%TICKETS_ANSWER%% a USING (ticketID)
                WHERE t.ownerID = :userID GROUP BY a.ticketID ORDER BY t.ticketID DESC;";

                $ticketResult = $db->select($sql, array(
                        ':userID'       => $USER['id']
                ));

                $ticketList             = array();
                
                foreach($ticketResult as $ticketRow) {
                        $ticketRow['time']      = _date($LNG['php_tdformat'], $ticketRow['time'], $USER['timezone']);

                        $ticketList[$ticketRow['ticketID']]     = $ticketRow;
                }
                
                $this->assign(array(
                        'ticketList'    => $ticketList
                ));
                        
                $this->display('page.ticket.default.tpl');
        }
        
        function create() 
        {
                /* v2.4.30 — Unificación: el formulario de nuevo ticket vive en el Centro de Soporte */
                $this->redirectTo('game.php?page=soporte&mode=ticketCrear');

                $categoryList   = $this->ticketObj->getCategoryList();
                
                $this->assign(array(
                        'categoryList'  => $categoryList,
                ));
                        
                $this->display('page.ticket.create.tpl');               
        }
        
        function send() 
        {
                global $USER, $LNG;
                                
                $ticketID       = HTTP::_GP('id', 0);
                $categoryID     = HTTP::_GP('category', 0);
                $message        = HTTP::_GP('message', '', true);
                $subject        = HTTP::_GP('subject', '', true);
                
                if(empty($message)) {
                        if(empty($ticketID)) {
                                /* v2.4.30 — Unificación */
                                $this->redirectTo('game.php?page=soporte&mode=ticketCrear');
                        } else {
                                $this->redirectTo('game.php?page=soporte&tab=tickets&mode=ticketVer&id='.$ticketID);
                        }
                }

                if(empty($ticketID))
                {
                        if(empty($subject))
                        {
                                $this->printMessage($LNG['ti_error_no_subject'], array(array(
                                        'label' => $LNG['sys_back'],
                                        'url'   => 'javascript:window.history.back()'
                                )));
                        }
                        /* v2.4.30 — los tickets nuevos pasan por el límite de 3 abiertos del hub */

                        $ticketID       = $this->ticketObj->createTicket($USER['id'], $categoryID, $subject);
                } else {
                        $db = Database::get();

                        $sql = "SELECT status FROM %%TICKETS%% WHERE ticketID = :ticketID;";
                        $ticketStatus = $db->selectSingle($sql, array(
                                ':ticketID'     => $ticketID
                        ), 'status');

                        if ($ticketStatus == 2)
                        {
                                $this->printMessage($LNG['ti_error_closed']);
                        }
                }
                        
                $this->ticketObj->createAnswer($ticketID, $USER['id'], $USER['username'], $subject, $message, 0);
                /* v2.4.30 — Unificación */
                $this->redirectTo('game.php?page=soporte&tab=tickets&mode=ticketVer&id='.$ticketID);
        }
        
        function view() 
        {
                global $USER, $LNG;
                
                require 'includes/classes/BBCode.class.php';

                $db = Database::get();

                $ticketID                       = HTTP::_GP('id', 0);

                $sql = "SELECT a.*, t.categoryID, t.status FROM %%TICKETS_ANSWER%% a INNER JOIN %%TICKETS%% t USING(ticketID) WHERE a.ticketID = :ticketID AND t.ownerID = :userID ORDER BY a.answerID;";
                $answerResult = $db->select($sql, array(
                        ':ticketID'     => $ticketID,
                        ':userID'       => $USER['id']
                ));

                $answerList                     = array();

                if(empty($answerResult)) {
                        $this->printMessage(sprintf($LNG['ti_not_exist'], $ticketID), array(array(
                                'label' => $LNG['sys_back'],
                                'url'   => 'game.php?page=soporte&tab=tickets'
                        )));
                }

                $ticket_status = 0;

                foreach($answerResult as $answerRow) {
                        $answerRow['time']              = _date($LNG['php_tdformat'], $answerRow['time'], $USER['timezone']);
                        $answerRow['message']   = BBCode::parse($answerRow['message']);
                        $answerList[$answerRow['answerID']]     = $answerRow;
                        if (empty($ticket_status))
                        {
                                $ticket_status = $answerRow['status'];
                        }
                }

                /* v2.4.30 — Unificación: el hilo del ticket se ve en el Centro de Soporte */
                $this->redirectTo('game.php?page=soporte&tab=tickets&mode=ticketVer&id='.$ticketID);
        }
}