from pathlib import Path
import subprocess
import time
import sys
import os
import shutil
import shlex

def get_path(filename):
	"""Получает путь к файлу внутри временной папки бинарника и выдает права +x"""
	if hasattr(sys, '_MEIPASS'):
		path = os.path.join(sys._MEIPASS, filename)
	else:
		path = os.path.join(os.path.abspath("."), filename)

	if filename in ["spd_dump", "adb", "fastboot"] and os.path.exists(path):
		try:
			os.chmod(path, 0o755)
		except Exception:
			pass
	return path

def run_spd_dump(cmd_args):
	"""Запускает spd_dump, временно извлекая ВСЕ вшитые файлы наружу"""
	spd = get_path("spd_dump")
	fdl1 = get_path("fdl1-dl.bin")
	fdl2 = get_path("fdl2-dl.bin")

	if not os.path.exists(spd):
		print(f"\n[🔴] Критическая ошибка: spd_dump не найден по пути: {spd}")
		return subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr="spd_dump missing")

	all_embedded_files = [
		"custom_exec_no_verify_65015f08.bin", 
		"custom_exec_no_verify_65015f48.bin",
		"fdl1-sign.bin",
		"fdl2-cboot.bin",
		"fdl2-sign.bin",
		"partition.xml",
		"partition_1770734435.xml",
		"pgpt.bin",
		"serenity.xml",
		"serenity_k515_in.xml",
		"StorageType"
	]

	copied_files = []

	if hasattr(sys, '_MEIPASS'):
		for f_name in all_embedded_files:
			ext_p = os.path.join(os.path.abspath("."), f_name)
			int_p = os.path.join(sys._MEIPASS, f_name)
			if not os.path.exists(ext_p) and os.path.exists(int_p):
				shutil.copy(int_p, ext_p)
				copied_files.append(ext_p)

	full_cmd = [
		spd, 
		"exec_addr", "0x65015f08", 
		"fdl", fdl1, "0x65000800", 
		"fdl", fdl2, "0x9efffe00"
	] + shlex.split(cmd_args)

	try:
		process = subprocess.run(full_cmd, shell=False, capture_output=True, text=True)
	except Exception as e:
		process = subprocess.CompletedProcess(args=full_cmd, returncode=1, stdout="", stderr=str(e))

	for cp_file in copied_files:
		if os.path.exists(cp_file):
			try:
				os.remove(cp_file)
			except Exception:
				pass

	return process

def disclaimer():
	if os.path.exists(".agreed"):
		return

	os.system('clear' if os.name == 'posix' else 'cls')
	print("===============!!!ВНИМАНИЕ!!!===============")
	print("Я не несу ответственность за ваши")
	print("устройства. Все манипуляции вы")
	print("делаете на свой страх и риск!")
	print("============================================")
	print("[1] Я согласен")
	print("[2] Выход")
	print("============================================")
	print("")

	choice = input("Выбери действие: ").strip()

	if choice == "1":
		with open(".agreed", "w") as f:
			f.write("1")
	else:
		print("\n[!] Работа утилиты прекращена.")
		sys.exit()

def adb_menu():
	os.system('clear' if os.name == 'posix' else 'cls')
	adb_bin = get_path("adb")
	print("==============Работа через ADB==============")
	print("[1] Перезагрузить телефон")
	print("[2] Перезагрузка в Recovery")
	print("[3] Перезагрузка в Fastboot")
	print("[4] Перезагрузка в FastbootD")
	print("[5] Удаление приложений")
	print("[6] Назад ")
	print("============================================")
	print("")
	adbv = input("Выбери дествие: ").strip()
	match adbv:
		case "1":
			print("")
			print("Перезагрузка телефона..")
			subprocess.run([adb_bin, "reboot"])
			print("")
			input("Нажмите Enter...")
			adb_menu()
		case "2":
			print("")
			print("Перезагрузка в Recovery...")
			subprocess.run([adb_bin, "reboot", "recovery"])
			print("")
			input("Нажмите Enter...")
			adb_menu()
		case "3":
			print("")
			print("Перезагрузка в Fastboot...")
			subprocess.run([adb_bin, "reboot", "bootloader"])
			input("Нажмите Enter...")
			adb_menu()
		case "4":
			print("")
			print("Перезагрузка в FastbootD...")
			subprocess.run([adb_bin, "reboot", "fastboot"])
			input("Нажмите Enter...")
			adb_menu()
		case "5":
			input("")
			print("В разработке...")
			input("Нажмите Enter...")
			adb_menu()
		case "6":
			main_menu()
			input("Нажмите Enter...")
		case "деловая утка":
			print("")
			print("R.E.P.O Duck")
			print("")
			input("\nНажмите Enter...")
			adb_menu() 
		case _:
			print("Такого пункта нет! Попробуйте еще раз.")
			input("\nНажмите Enter...")
			adb_menu()

def fastboot_menu(folder_name="GSI_Flash"):
	os.system('clear' if os.name == 'posix' else 'cls')
	folder_path = Path(__file__).parent / folder_name
	os.makedirs("GSI_Flash", exist_ok=True)
	sudo_uid = os.environ.get('SUDO_UID')
	sudo_gid = os.environ.get('SUDO_GID')
	if sudo_uid and sudo_gid:
		os.chown("GSI_Flash", int(sudo_uid), int(sudo_gid))
	
	adb_bin = get_path("adb")
	fastboot_bin = get_path("fastboot")

	print("=========Прошивка Generic System Image=======")
	print("[1] Прошить GSI")
	print("[2] Назад")
	print("=============================================")
	print("")
	cfb = input("Выберите действие: ").strip()
	match cfb:
		case "2":
			main_menu()
		case "1":
			print("==========================================")
			print("Убедитесь, что файл с GSI прошивкой")
			print("в формате .img находится в папке GSI_Flash")
			print("==========================================")
			print("")

			input("\nНажмите Enter")
			print("")

			img_files = []
			archive_files = []
			for file in folder_path.iterdir():
				if file.is_file():
					match file.suffix.lower():
						case '.img':
							if file.stat().st_size >= 100 * 1024 * 1024:
								img_files.append(file)
								print(f"[{len(img_files)}] {file.name}")
						case '.zip' | '.rar' | '.7z' | '.tar' | '.gz' | '.xz':
							archive_files.append(file)
						case _:
							pass
			if not img_files:
				if archive_files:
					print("\n[Предупреждение] В папке есть архивы, но они не распакованы:")
					for arch in archive_files:
						print(f' - "{arch.name}"')
					print("Распакуйте их любым архиватором.")
					input("\nНажмите Enter для возврата...")
					fastboot_menu()
					return None
			print("======Список GSI, доступных для прошивки=====")
			for i, file in enumerate(img_files, 1):
				print(f"[{i}] {file.name}")
			print("=============================================")
			try:
				choice = input("\nВведите номер GSI для выбора: ")
				index = int(choice) - 1

				if 0 <= index < len(img_files):
					selected_file = img_files[index]
					print(f"Успешно выбрано: {selected_file.name}")

					gsi_path = str(selected_file)
					real_size = selected_file.stat().st_size

					print("\n[Шаг №1] Проверяю режим подключения устройства...")
					adb_check = os.popen(f"'{adb_bin}' devices").read()
					fastboot_check = os.popen(f"'{fastboot_bin}' devices").read()

					if "device" in adb_check.replace("List of devices attached", ""):
						print("[Шаг №2] Найден телефон в режиме ADB. Перезагружаю в Fastbootd...")
						os.system(f"'{adb_bin}' reboot fastboot")
						print("[+] Ожидаю загрузку режима (10 сек)...")
						time.sleep(10)
					elif fastboot_check.strip():
						print("[Шаг №2] Найден телефон в режиме Fastboot. Перезагружаю в Fastbootd...")
						os.system(f"'{fastboot_bin}' reboot fastboot")
						print("[Шаг №2.1] Ожидаю загрузку режима (10 сек)...")
						time.sleep(10)
					else:
						print("[!] Устройство не обнаружено. Убедись, что кабель подключен.")
						input("Нажмите Enter, чтобы всё равно попытаться продолжить...")

					size_input = input(f"\nВведите размер раздела system_a [Enter — Авто: {real_size} байт]: ").strip()
					gsi_size = size_input if size_input else str(real_size)

					print("\n[Шаг №3] Переключаю слот и подготавливаю разделы...")
					os.system(f"'{fastboot_bin}' set_active a")

					os.system(f"'{fastboot_bin}' delete-logical-partition system_a")
					os.system(f"'{fastboot_bin}' delete-logical-partition product_a")
					os.system(f"'{fastboot_bin}' delete-logical-partition system_ext_b")
					os.system(f"'{fastboot_bin}' delete-logical-partition system_b")
					os.system(f"'{fastboot_bin}' delete-logical-partition product_b")

					print("\n[Шаг №3.1] Очищаю cust и данные (Wipe)...")
					os.system(f"'{fastboot_bin}' erase cust")
					os.system(f"'{fastboot_bin}' -w")

					print(f"\n[Шаг №4] Создаю раздел system_a размером {gsi_size} байт...")
					if os.system(f"'{fastboot_bin}' create-logical-partition system_a {gsi_size}") != 0:
						print("\n[E] Ошибка: Не удалось создать логический раздел system_a!")
						print("[!] Fastboot вернул FAILED. Скорее всего, в super-блоке физически нет места.")
						input("\nНажмите Enter для возврата в меню...")
						fastboot_menu()
						return None

					print("\n[Шаг №4.1] Прошиваю GSI... Не трогай кабель!")
					if os.system(f"'{fastboot_bin}' flash system_a '{gsi_path}'") != 0:
						print("\n[E] Ошибка: Сбой при прошивке образа в раздел system_a!")
						print("[!] Fastboot вернул FAILED. Проверь кабель или целостность файла .img.")
						input("\nНажмите Enter для возврата в меню...")
						fastboot_menu()
						return None

					print("\n[С] Прошивка успешно завершена!")
					input("\nНажмите Enter для возврата в меню...")
					fastboot_menu()
				else:
					print("Ошибка: Нет файла под таким номером.")
			except ValueError:
				print("Ошибка: Введите корректное число.")

			input("\nНажмите Enter, чтобы вернуться в меню...")
			fastboot_menu()
			return None

def brom_menu():
	os.system('clear' if os.name == 'posix' else 'cls')
	print("==============Работа через BROM=============")
	print("[1] Полный бекап прошивки")
	print("[2] Дамп выбраного раздела")
	print("[3] Прошить бекап прошивки")
	print("[4] Прошить выбранный раздел")
	print("[5] Прошить несколько разделов")
	print("[6] Назад")
	print("============================================")
	print("")
	cbrom = input("Выбери действие: ").strip()
	match cbrom:
		case "1":
			dump_all_partitions()
		case "2":
			dump_single_partition()
		case "3":
			flash_all_partitions()
		case "4":
			flash_single_partition()
		case "5":
			flash_multiple_partitions()
		case "6":
			main_menu()
		case _:
			print("Такого пункта нет!")
			input("Нажмите Enter...")
			brom_menu()

def flash_multiple_partitions():
	os.system('clear' if os.name == 'posix' else 'cls')
	print("=============Прошить несколько разделов===========")
	print("[1] Начать")
	print("[2] Отмена")
	print("==================================================")
	print("")
	choice = input("Выбери действие: ").strip()

	if choice == "1":
		print("[1] dump")
		print("[2] backup")
		print("==================================================")
		f_choice = input("Выбери папку-источник: ").strip()

		if f_choice == "1":
			folder = "dump"
		elif f_choice == "2":
			folder = "backup"
		else:
			print("[!] Неверный выбор.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
			return None

		if not os.path.exists(folder):
			print(f"[!] Папка '{folder}' не найдена.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
			return None

		partitions_input = input("\nВведите имена разделов через пробел (например: boot_a vbmeta_a): ").strip()

		if not partitions_input:
			print("[!] Список разделов не может быть пустым.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
			return None

		partitions = partitions_input.split()
		w_actions = " ".join([f"w {p}" for p in partitions])

		print(f"\nВыбраны разделы: {', '.join(partitions)} из папки {folder}")
		print("Подключите выключенное устройство с зажатыми кнопками громкости...")
		print("Ожидание подключения девайса...")

		process = run_spd_dump(f"exec path {folder} {w_actions} reset")

		print(process.stdout)
		if process.stderr:
			print(process.stderr)

		full_log = (process.stdout + process.stderr).lower()
		if process.returncode != 0 or "failed" in full_log or "timeout" in full_log:
			print("\n[E] Ошибка: Сбой при прошивке разделов!")
			print("[!] Утилита завершилась со сбоем или отвалилась по таймауту USB.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
		else:
			print(f"\n[C] Успешно! Выбранные разделы из папки {folder} прошиты.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
	else:
		brom_menu()

def flash_all_partitions():
	os.system('clear' if os.name == 'posix' else 'cls')
	print("==============Прошить бекап прошивки==============")
	print("[1] Начать прошивку")
	print("[2] Отмена")
	print("==================================================")
	print("")
	choice = input("Выбери действие: ").strip()

	if choice == "1":
		if not os.path.exists("backup"):
			print("[!] Папка 'backup' не найдена.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
			return None

		print("\nПодключите телефон в режмие BROM")
		print("Ожидание подключения девайса...")

		process = run_spd_dump("exec path backup w all reset")

		print(process.stdout)
		if process.stderr:
			print(process.stderr)

		full_log = (process.stdout + process.stderr).lower()
		if process.returncode != 0 or "failed" in full_log or "timeout" in full_log:
			print("\n[E] Ошибка: Сбой при прошивке бекапа!")
			print("[!] Утилита завершилась со сбоем или отвалилась по таймауту USB.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
		else:
			print("\n[С] Успешно! Полный бекап из папки backup прошит в устройство.")
			input("\nНажмите Enter для возврата в меню...")
			brom_menu()
	else:
		brom_menu()

def flash_single_partition():
	print("===========Прошивка одного раздела==========")
	print("[1] Прошить файлы из папки dump ")
	print("[2] Прошить файлы из папки backup")
	print("============================================")

	choice = input("Выберите папку с файлами: ").strip()

	if choice == "1":
		folder = "dump"
	elif choice == "2":
		folder = "backup"
	else:
		print("[!] Неверный выбор.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
		return None

	if not os.path.exists(folder):
		print(f"[!] Папка '{folder}' не найдена.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
		return None

	partition_name = input("Введите точное имя раздела для прошивки (например, boot_a): ").strip()

	if not partition_name:
		print("[!] Имя раздела не может быть пустым.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
		return None

	print(f"\nВыбран раздел: {partition_name} из папки {folder}")
	print("Подключите выключенное устройство с зажатыми кнопками громкости...")
	print("Ожидание подключения девайса...")

	process = run_spd_dump(f"exec path {folder} w {partition_name} reset")

	print(process.stdout)
	if process.stderr:
		print(process.stderr)

	full_log = (process.stdout + process.stderr).lower()
	if process.returncode != 0 or "failed" in full_log or "timeout" in full_log:
		print(f"\n[E] Ошибка: Сбой при прошивке раздела '{partition_name}'!")
		print("[!] Утилита завершилась со сбоем или отвалилась по таймауту USB.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
	else:
		print(f"\n[C] Успешно! Раздел {partition_name} из папки {folder} прошит.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()

def flash_all_backup():
	print("============================================")
	print("[        Прошивка полного бекапа           ]")
	print("============================================")
	print("Подключите выключенное устройство с зажатыми кнопками громкости...")
	print("Ожидание подключения девайса...")

	process = run_spd_dump("exec path backup w all reset")

	print(process.stdout)
	if process.stderr:
		print(process.stderr)

	full_log = (process.stdout + process.stderr).lower()
	if process.returncode != 0 or "failed" in full_log or "timeout" in full_log:
		print("\n[E] Ошибка: Сбой при прошивке бекапа!")
		print("[!] Утилита завершилась со сбоем или отвалилась по таймауту USB.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
	else:
		print("\n[C] Успешно! Полный бекап из папки backup прошит в устройство.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()

def dump_all_partitions():
	os.makedirs("backup", exist_ok=True)

	sudo_uid = int(os.environ.get('SUDO_UID', 0))
	sudo_gid = int(os.environ.get('SUDO_GID', 0))

	if sudo_uid and sudo_gid:
		os.chown("backup", sudo_uid, sudo_gid)
	print("")
	print("============================================")
	print("[              Бекап прошивки              ]")
	print("============================================")
	print("")
	print("Подключите выключенное устройство с зажатыми кнопками громкости...")
	print("Ожидание подключения девайса...")

	process = run_spd_dump("exec path backup r all reset")

	print(process.stdout)
	if process.stderr:
		print(process.stderr)

	if sudo_uid and sudo_gid:
		for root_dir, dirs, files in os.walk("backup"):
			for d in dirs:
				os.chown(os.path.join(root_dir, d), sudo_uid, sudo_gid)
			for f in files:
				os.chown(os.path.join(root_dir, f), sudo_uid, sudo_gid)

	full_log = (process.stdout + process.stderr).lower()
	if process.returncode != 0 or "failed" in full_log or "timeout" in full_log:
		print("\n[E] Ошибка: Сбой при создании полного дампа!")
		print("[!] Утилита завершилась со сбоем или отвалилась по таймауту USB.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
	else:
		print("\n[C] Успешно! Полный дамп всех разделов сохранен в папку backup/")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()

def dump_single_partition():
	os.makedirs("dump", exist_ok=True)

	sudo_uid = int(os.environ.get('SUDO_UID', 0))
	sudo_gid = int(os.environ.get('SUDO_GID', 0))

	if sudo_uid and sudo_gid:
		os.chown("dump", sudo_uid, sudo_gid)

	print("============================================")
	print("             Дамп одного раздела            ")
	print("============================================")
	partition_name = input("Введите точное имя раздела (например, boot_a): ").strip()

	if not partition_name:
		print("[!] Имя раздела не может быть пустым.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
		return None

	print(f"\nВыбран раздел: {partition_name}")
	print("Подключите выключенное устройство с зажатыми кнопками громкости...")
	print("Ожидание подключения девайса...")

	process = run_spd_dump(f"exec path dump r {partition_name} reset")

	print(process.stdout)
	if process.stderr:
		print(process.stderr)

	if sudo_uid and sudo_gid:
		for root_dir, dirs, files in os.walk("dump"):
			for d in dirs:
				os.chown(os.path.join(root_dir, d), sudo_uid, sudo_gid)
			for f in files:
				os.chown(os.path.join(root_dir, f), sudo_uid, sudo_gid)

	full_log = (process.stdout + process.stderr).lower()
	if process.returncode != 0 or "failed" in full_log or "timeout" in full_log:
		print(f"\n[E] Ошибка: Сбой при создании дампа '{partition_name}'!")
		print("[!] Утилита завершилась со сбоем или отвалилась по таймауту USB.")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()
	else:
		print(f"\n[C] Успешно! Раздел сохранен в dump/{partition_name}.img")
		input("\nНажмите Enter для возврата в меню...")
		brom_menu()

def main_menu():
	os.system('clear' if os.name == 'posix' else 'cls')
	print("Добро пожаловать в UnisocTool v0.1 By @Hel1w0rld")
	print("")
	print("============================================")
	print("[1] Работа через ADB")
	print("[2] Прошивка GSI")
	print("[3] Работа через BootROM")
	print("[4] Выход")
	print("============================================")
	print("")

	choice = input("Выбери действие: ").strip()
	print("")
	
	match choice:
		case "1":
			adb_menu()
		case "2":
			fastboot_menu()
		case "3":
			brom_menu()
		case "4":
			print("Закрытие программы...")
			sys.exit()
		case "Team Fortress":
			print("Класс! прямо как во втором Team Fortress")
			input("\nНажмите Enter...")
			main_menu()
		case "Author":
			print("Автор: @Hel1w0rld")
			input("\nНажмите Enter...")
			main_menu()
		case _:
			print("Такого пункта нет! Попробуйте еще раз.")
			input("\nНажмите Enter...")
			main_menu()

if __name__ == "__main__":
	if os.geteuid() != 0:
		os.system('clear' if os.name == 'posix' else 'cls')
		print("================Fatal Error=================")
		print("UnisocTool обязательно должен")
		print("быть запущен через sudo!")
		print("============================================")
		input("\nНажмите Enter...")
		sys.exit(1)
	disclaimer()
	main_menu()
